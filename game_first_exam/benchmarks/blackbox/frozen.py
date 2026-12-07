"""Author blind controllers with Harbor, then run their verified bytes offline."""

import argparse
from collections import Counter
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from efe import load_env
import files_image
from game_preflight import validate_task
from game_reports import summarize_trial
from prepare_games import load_suite
from task_conventions import normalize
from write_task_results import not_a_result

VALIDATOR = Path(__file__).with_name("submission.py")
sys.path.insert(0, str(VALIDATOR.parent))
from submission import read_controller

RUNNER = """\
import hashlib
import os
from pathlib import Path

file = Path("/solution/controller.py")
digest = Path("/solution/controller.sha256").read_text().strip()
if hashlib.sha256(file.read_bytes()).hexdigest() != digest:
    raise RuntimeError("controller digest mismatch")
file.chmod(0o444)
file.parent.chmod(0o555)
os.setgroups([])
os.setgid(65534)
os.setuid(65534)
os.chdir("/tmp")
os.execve("/usr/local/bin/python", ["python", "-B", str(file)],
          {"PATH": "/usr/local/bin:/usr/bin:/bin", "PYTHONPATH": "/app",
           "HOME": "/tmp", "PYTHONUNBUFFERED": "1"})
"""


def write_executable(path, text):
    path.write_text(text)
    path.chmod(0o755)


def author_task(task, source, timeout, reference):
    for folder in ("environment", "tests", "solution"):
        (task / folder).mkdir(parents=True)
    dockerfile = source / "environment/Dockerfile"
    shutil.copyfile(dockerfile, task / "environment/Dockerfile")
    interface = (source / "instruction.md").read_text().split("## Client", 1)[1].split("## External material", 1)[0]
    interface = interface.replace("/app/output/board.png", "/tmp/board.png")
    (task / "instruction.md").write_text(f"""# Black Box controller

Find a placement of the hidden balls consistent with the native beam puzzle.
Write one self-contained Python file to `/app/output/controller.py`.
During this authoring session you have the public client and can test your code
with synthetic inputs. Your submitted program will see the actual puzzle for
the first time when it calls `GameClient.observe()` in a separate container.

The submitted file runs once after it is frozen. Use the Python standard
library and the public client. Once running, the program can observe and act
until the puzzle ends. It must run unattended. Use `/tmp` for temporary files.
The authoring session and the later execution each have {timeout:g} seconds.
Your program can read the action budget via `GameClient.spec()`. Each trial has
one episode. Native completion scores 1. An unfinished puzzle scores 0.

Use the supplied materials and your own code. Do not look up or download
solutions, policies or demonstrations.

## Client{interface}""")
    (task / "task.toml").write_text(f"""schema_version = "1.3"
artifacts = ["/app/output/controller.py"]
[task]
name = "game-exam/{task.name}"
[metadata]
task_type = "policy"
[agent]
timeout_sec = {timeout:g}
network_mode = "allowlist"
allowed_hosts = []
[environment]
build_timeout_sec = 1200
cpus = 1
memory_mb = 1024
storage_mb = 2048
[verifier]
timeout_sec = 60
environment_mode = "separate"
network_mode = "no-network"
""")
    shutil.copyfile(VALIDATOR, task / "tests/submission.py")
    (task / "tests/Dockerfile").write_text(dockerfile.read_text().splitlines()[0]
                                           + "\nCOPY test.sh submission.py /tests/\n")
    write_executable(task / "tests/test.sh", "#!/bin/sh\nset -eu\nexec python /tests/submission.py\n")
    if reference:
        actions = json.loads((source / "solution/actions.json").read_text())
        (task / "solution/controller.py").write_text(
            "import os\nfrom pathlib import Path\nfrom game_client import GameClient\n"
            "assert os.getuid() == 65534 and 'OPENAI_API_KEY' not in os.environ\n"
            "assert not os.access(Path(__file__), os.W_OK)\n"
            f"actions = {actions!r}\n"
            "game = GameClient()\nview = game.observe()\n"
            "for action in actions:\n    view = game.step(action, view['step'])\n"
            "assert view['done'] and view['observation']['native_status'] == 1\n")
        write_executable(task / "solution/solve.sh",
                         "#!/bin/sh\nset -eu\ncp /solution/controller.py /app/output/controller.py\n")


def freeze(result_path):
    result = json.loads(result_path.read_text())
    error = (result.get("exception_info") or {}).get("exception_type")
    rewards = (result.get("verifier_result") or {}).get("rewards") or {}
    if error not in (None, "AgentTimeoutError"):
        return "infrastructure", None
    if rewards.get("reward") != 1:
        if not_a_result(result_path.parent, result, rewards):
            return "infrastructure", None
        return "no_submission", None
    trial = result_path.parent
    artifact = trial / "artifacts/app/output/controller.py"
    if any(parent.is_symlink() for parent in (artifact.parent, artifact.parent.parent, trial / "artifacts")):
        raise ValueError("unexpected symlink in collected controller path")
    code = read_controller(artifact)
    digest = hashlib.sha256(code).hexdigest()
    if digest != (trial / "verifier/controller.sha256").read_text().strip():
        raise ValueError("submission digest differs from the isolated verifier")
    return "submitted", (code, digest)


def execution_task(destination, row, source, code, digest):
    shutil.copytree(source, destination)
    solution = destination / "solution"
    (solution / "actions.json").unlink()
    (solution / "controller.py").write_bytes(code)
    (solution / "controller.sha256").write_text(digest + "\n")
    (solution / "run_controller.py").write_text(RUNNER)
    write_executable(solution / "solve.sh", "#!/bin/sh\nset -eu\nexec python /solution/run_controller.py\n")
    normalize(destination)
    validate_task(row, destination)


def harbor_job(output, name, tasks, agent, parallel):
    config = output / f"{name}.json"
    config.write_text(json.dumps({
        "tasks": [{"path": str(task)} for task in tasks], "agents": [agent],
        "n_attempts": 1, "retry": {"max_retries": 0}, "n_concurrent_trials": parallel,
    }, indent=2) + "\n")
    with (output / f"{name}.log").open("w") as log:
        subprocess.run([sys.executable, "-m", "harbor.cli.main", "run", "-c", str(config),
                        "--jobs-dir", str(output / "jobs"), "--job-name", name, "-y"],
                       cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, check=True)
    return output / "jobs" / name


def run(output, agent, attempts, parallel):
    if version("harbor") != "0.23.0":
        raise ValueError("install Harbor 0.23.0")
    output.mkdir(mode=0o700, parents=True)
    suite, plans = load_suite("blackbox")
    for image in suite["files_images"]:
        files_image.build(image)
    author_paths = []
    cases = {}
    for attempt in range(1, attempts + 1):
        for number, row in enumerate(suite["tasks"], 1):
            source, config, _ = plans[row["name"]]
            author = output / "author-tasks" / f"blackbox-author-{attempt}-{number}"
            timeout = config["agent"]["timeout_sec"]
            author_task(author, source, timeout, agent["name"] == "oracle")
            cases[author.name] = (attempt, row, source)
            author_paths.append(author)
    authors = harbor_job(output, "author", author_paths, agent, parallel)

    entries = {}
    for path in sorted(authors.glob("*/result.json")):
        payload = json.loads(path.read_text())
        author_id = payload["task_name"].rsplit("/", 1)[-1]
        attempt, row, source = cases[author_id]
        status, controller = freeze(path)
        result = entries[author_id] = {
            "task": row["name"], "attempt": attempt, "status": status, "author_result": str(path),
            "author_exception": (payload.get("exception_info") or {}).get("exception_type"),
        }
        if controller:
            code, digest = controller
            target = output / "execution-tasks" / author_id / row["name"]
            execution_task(target, row, source, code, digest)
            result.update(controller_sha256=digest, execution_task=str(target))

    for author_id, (attempt, row, _) in cases.items():
        entries.setdefault(author_id, {"task": row["name"], "attempt": attempt, "status": "infrastructure"})
    report = output / "frozen-report.json"
    report.write_text(json.dumps(entries, indent=2) + "\n")
    for attempt in range(1, attempts + 1):
        pending = {author_id: Path(entry["execution_task"]) for author_id, entry in entries.items()
                   if entry["attempt"] == attempt and "execution_task" in entry}
        if not pending:
            continue
        job = harbor_job(output, f"execute-{attempt}", pending.values(), {"name": "oracle"}, parallel)
        for path in job.glob("*/result.json"):
            payload = json.loads(path.read_text())
            author_id = Path(payload["config"]["task"]["path"]).parent.name
            pending.pop(author_id)
            row = summarize_trial(path)
            if not row["valid"]:
                status = "infrastructure"
            elif row["success"] == 1:
                status = "solved"
            elif row["exception"] == "AgentTimeoutError" or row["terminal_reason"] == "time_limit":
                status = "execution_timeout"
            else:
                status = "unsolved"
            entries[author_id].update(status=status, execution=row, execution_result=str(path))
        for author_id in pending:
            entries[author_id]["status"] = "infrastructure"
        report.write_text(json.dumps(entries, indent=2) + "\n")
    for row in suite["tasks"]:
        counts = Counter(entry["status"] for entry in entries.values() if entry["task"] == row["name"])
        print(row["name"], dict(counts))
    print(report)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--attempts", type=int, default=1)
    parser.add_argument("--parallel", type=int, default=3)
    args = parser.parse_args()
    output = args.output.resolve()
    if output.is_relative_to(ROOT) or args.attempts < 1 or args.parallel < 1:
        parser.error("provide a new output directory outside the repository and positive counts")
    (agent,) = json.loads(args.profile.read_text())["agents"]
    load_env()
    run(output, agent, args.attempts, args.parallel)


if __name__ == "__main__":
    main()
