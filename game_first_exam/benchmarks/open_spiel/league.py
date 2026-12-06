"""Author and play a side-swapped round robin for one native OpenSpiel game."""
import argparse
from collections import Counter
from contextlib import ExitStack
import csv
from hashlib import sha256
from importlib.metadata import version
from io import StringIO
from itertools import combinations
import json
import os
from pathlib import Path
from random import Random
import re
from secrets import randbits, token_hex
import select
import shutil
import subprocess
import sys
from time import monotonic

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from league_game import ControllerFailure, play, start
from league_practice import EXAMPLES, examples

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from game_first_exam.runtime import controller_submission as submission
from game_first_exam.runtime.recording import Recorder

BASE = "docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db"
DEPENDENCIES_IMAGE = "game-exam-open-spiel-deps"
INSTALL = ("COPY requirements.txt /tmp/requirements.txt\n"
           "RUN pip install --no-cache-dir --only-binary=:all: --no-deps -r /tmp/requirements.txt && pip check\n")
AUTHOR_DEFAULTS = {"n_attempts": 1, "n_concurrent_trials": 1, "retry": {"max_retries": 0}}
MOVE_SECONDS = 10


def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False) + "\n")


def official_cases(track, seed):
    rng = Random(seed)
    cases = []
    for example in examples(track):
        case = {**example, "opening": [], "seed": rng.randrange(2**32, 2**63)}
        if track != "backgammon":
            while True:
                _, state, _ = start(case)
                opening = []
                for _ in range(4):
                    action = rng.choice(state.legal_actions())
                    opening.append(action)
                    state.apply_action(action)
                if all(other["parameters"] != case["parameters"] or other["opening"] != opening
                       for other in cases):
                    case["opening"] = opening
                    break
        cases.append(case)
    return cases


def stage_author(task, track, seconds, move_seconds, dependencies_image):
    env, tests, solution = (task / name for name in ("environment", "tests", "solution"))
    for directory in (env, tests, solution):
        directory.mkdir(parents=True)
    for name in ("league_game.py", "league_practice.py"):
        shutil.copyfile(HERE / name, env / name)
    shutil.copyfile(submission.__file__, tests / "submission.py")
    (task / "instruction.md").write_text((HERE / "league_author.md").read_text().format(
        track=track, seconds=seconds, move_seconds=move_seconds))
    task_id = f"embodied-first-exam/open-spiel-{track}-controller"
    (task / "task.toml").write_text(
        'schema_version = "1.3"\nartifacts = ["/app/output/controller.py"]\n'
        f'[task]\nname = "{task_id}"\n[metadata]\ntask_type = "policy"\n'
        f'[agent]\ntimeout_sec = {seconds}\nnetwork_mode = "allowlist"\nallowed_hosts = []\n'
        '[environment]\nbuild_timeout_sec = 1200\ncpus = 1\nmemory_mb = 1024\nstorage_mb = 2048\n'
        '[verifier]\ntimeout_sec = 60\nenvironment_mode = "separate"\nnetwork_mode = "no-network"\n')
    (env / "Dockerfile").write_text(
        f"FROM {dependencies_image}\n"
        "RUN sed -i 's|http://deb.debian.org|https://deb.debian.org|g' /etc/apt/sources.list.d/debian.sources"
        " && apt-get -o Acquire::Retries=3 update && apt-get install -y --no-install-recommends "
        "bash curl git nodejs npm ca-certificates ripgrep && rm -rf /var/lib/apt/lists/*\n"
        "RUN npm install -g @openai/codex@0.167.1 && npm cache clean --force\n"
        "COPY league_game.py league_practice.py /app/\nRUN mkdir -p /app/output\nWORKDIR /app\n")
    (tests / "Dockerfile").write_text(f"FROM {BASE}\nCOPY test.sh submission.py /tests/\n")
    # The verifier reads the collected artifact. It compiles and hashes it without importing it.
    (tests / "test.sh").write_text(
        "#!/bin/sh\nset -eu\nrm -f /logs/verifier/reward.txt /logs/verifier/reward.json "
        "/logs/verifier/controller.sha256\npython /tests/submission.py\n")
    (tests / "test.sh").chmod(0o755)
    (solution / "controller.py").write_text('def act(view):\n    return view["legal_actions"][0]["id"]\n')
    (solution / "solve.sh").write_text("#!/bin/sh\nset -eu\ncp /solution/controller.py /app/output/controller.py\n")
    (solution / "solve.sh").chmod(0o755)
    return task_id


def load_profile(path):
    from harbor.agents.factory import AgentFactory
    from harbor.models.trial.config import AgentConfig

    raw = json.loads(path.read_text())
    if (not isinstance(raw, dict) or set(raw) - {"agents", *AUTHOR_DEFAULTS}
            or any(raw.get(key, value) != value for key, value in AUTHOR_DEFAULTS.items())
            or not isinstance(raw.get("agents"), list)
            or len(raw.get("agents", [])) != 1):
        raise ValueError(f"{path}: expected one native Harbor agent and no job overrides")
    agent, = raw["agents"]
    if (not isinstance(agent, dict) or set(agent) - {"name", "model_name", "kwargs", "extra_allowed_hosts"}
            or agent.get("name") not in AgentFactory.registered_names()):
        raise ValueError(f"{path}: expected a built-in Harbor agent")
    AgentConfig.model_validate(agent)
    for host in agent.get("extra_allowed_hosts", []):
        if not re.fullmatch(r"[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+", host):
            raise ValueError(f"{path}: list exact provider hostnames in extra_allowed_hosts")
    if agent["name"] in {"codex", "claude-code"}:
        kwargs = agent.setdefault("kwargs", {})
        if agent["name"] == "codex":
            kwargs["web_search"] = "disabled"
            kwargs.setdefault("config", {}).setdefault("features", {}).update(
                apps=False, plugins=False, image_generation=False)
        else:
            blocked = kwargs.get("disallowed_tools") or ""
            kwargs["disallowed_tools"] = ",".join(filter(None, (blocked, "WebSearch,WebFetch")))
    return agent


def author(output, task, task_id, label, agent):
    jobs = output / "author-jobs"
    config = output / f"author-{label}.json"
    write_json(config, {"tasks": [{"path": str(task)}], "agents": [agent], **AUTHOR_DEFAULTS})
    subprocess.run([sys.executable, "-m", "harbor.cli.main", "run", "-c", str(config),
                    "--jobs-dir", str(jobs), "--job-name", label, "-y", "--quiet"], check=True)
    job = jobs / label
    trials = list(job.glob("*/result.json"))
    if len(trials) != 1:
        raise ValueError(f"{label}: expected one Harbor trial in {job}")
    result = json.loads(trials[0].read_text())
    rewards = (result.get("verifier_result") or {}).get("rewards") or {}
    if (result.get("task_name") != task_id or not result.get("finished_at")
            or (result.get("agent_info") or {}).get("name") != agent["name"]
            or result.get("exception_info") is not None or result.get("verifier_environment_mode") != "separate"
            or rewards.get("reward") != 1):
        raise ValueError(f"{label}: Harbor did not produce a verified controller, see {trials[0]}")
    trial = trials[0].parent
    path = trial / "artifacts/app/output/controller.py"
    if any(folder.is_symlink() for folder in (path.parent, path.parent.parent, trial / "artifacts")):
        raise ValueError(f"{label}: unexpected symlink in Harbor artifact path")
    data = submission.read_controller(path)
    if sha256(data).hexdigest() != (trial / "verifier/controller.sha256").read_text().strip():
        raise ValueError(f"{label}: controller digest differs from the verifier")
    return data, str(trials[0].relative_to(output))


def build_worker(output):
    context = output / "worker-image"
    context.mkdir()
    for name in ("requirements.txt", "league_worker.py"):
        shutil.copyfile(HERE / name, context / name)
    (context / "Dockerfile").write_text(
        f"FROM {BASE} AS dependencies\n" + INSTALL + "FROM dependencies\nCOPY league_worker.py /league_worker.py\n"
        'ENTRYPOINT ["python", "-I", "-B", "-u", "/league_worker.py"]\n')
    suffix = token_hex(8)
    dependencies_tag = f"{DEPENDENCIES_IMAGE}:{suffix}"
    subprocess.run(["docker", "build", "--target", "dependencies", "-t", dependencies_tag, str(context)],
                   check=True, timeout=1200)
    image = subprocess.check_output(["docker", "build", "--quiet", str(context)],
                                    text=True, timeout=1200).strip()
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", image):
        raise RuntimeError("Docker did not return the immutable worker image ID")
    return image, dependencies_tag


class Worker:
    def __init__(self, image, source, stack):
        name = "open-spiel-" + token_hex(8)
        mount = StringIO()
        csv.writer(mount, lineterminator="\n").writerow(
            ["type=bind", f"source={source}", "target=/submission/controller.py", "readonly"])
        self.process = subprocess.Popen(
            ["docker", "run", "--rm", "-i", "--name", name, "--network", "none",
             "--read-only", "--tmpfs", "/tmp:rw,noexec,nosuid,size=32m", "--user", "65534:65534",
             "--cpus", "1", "--memory", "1g", "--pids-limit", "64", "--cap-drop", "ALL",
             "--security-opt", "no-new-privileges", "--log-driver", "none",
             "--mount", mount.getvalue().removesuffix("\n"), image],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=0)
        stack.callback(self.close, name)
        self.received = b""
        try:
            if self.read_line(monotonic() + 60) != b'{"ready": true}':
                raise ValueError("wrong worker greeting")
        except (ControllerFailure, ValueError) as exc:
            raise RuntimeError(f"Docker could not start the controller worker for {source.name}") from exc
        os.set_blocking(self.process.stdin.fileno(), False)

    def close(self, name):
        # The Docker client and its container have separate lifetimes.
        if self.process.poll() is None:
            self.process.kill()
        self.process.communicate(timeout=10)
        subprocess.run(["docker", "rm", "-f", name], stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, timeout=20)

    def read_line(self, deadline):
        while b"\n" not in self.received:
            if len(self.received) > 256:
                raise ControllerFailure("malformed_reply")
            ready, _, _ = select.select([self.process.stdout], [], [], max(0, deadline - monotonic()))
            if not ready:
                raise ControllerFailure("decision_timeout")
            part = os.read(self.process.stdout.fileno(), 257)
            if not part:
                raise ControllerFailure("controller_exited")
            self.received += part
        line, self.received = self.received.split(b"\n", 1)
        if len(line) > 256:
            raise ControllerFailure("malformed_reply")
        return line

    def move(self, observation, seconds):
        deadline = monotonic() + seconds
        data = memoryview((json.dumps(observation) + "\n").encode())
        while data:
            _, ready, _ = select.select([], [self.process.stdin], [], max(0, deadline - monotonic()))
            if not ready:
                raise ControllerFailure("decision_timeout")
            try:
                data = data[os.write(self.process.stdin.fileno(), data):]
            except BlockingIOError:
                continue
            except BrokenPipeError as exc:
                raise ControllerFailure("controller_exited") from exc
        try:
            return json.loads(self.read_line(deadline))
        except (ValueError, RecursionError) as exc:
            raise ControllerFailure("malformed_reply") from exc


def match(directory, image, entries, case, move_seconds):
    recorder = Recorder(directory)
    font = ImageFont.truetype("DejaVuSansMono.ttf", 16)

    def record(state, event):
        recorder.event({**event, "state_sha256": sha256(state.serialize().encode()).hexdigest()})
        frame = Image.new("RGB", (640, 448), "#192229")
        draw = ImageDraw.Draw(frame)
        draw.text((20, 16), f"{entries[0]}  vs  {entries[1]}  |  Ply {state.move_number()}",
                  font=font, fill="#a3d5f2")
        draw.multiline_text((20, 53), str(state), font=font, fill="white", spacing=2)
        recorder.frame(np.asarray(frame))

    try:
        with ExitStack() as stack:
            sources = [directory.parent.parent / "controllers" / f"{entry}.py" for entry in entries]
            workers = [Worker(image, source, stack) for source in sources]

            def choose(seat, observation):
                return workers[seat].move(observation, move_seconds)

            result = play(case, choose, record)
        if result["outcome"] == "forfeit":
            points = [0.0, 0.0]
            points[1 - result["seat"]] = 1.0
        else:
            values = result["returns"]
            points = [1.0, 0.0] if values[0] > values[1] else [0.0, 1.0]
            if values[0] == values[1]:
                points = [0.5, 0.5]
        result.update(entries=list(entries), points=points, case=case)
        recorder.event({"event": "result", **result})
        write_json(directory / "match.json", result)
        return result
    finally:
        recorder.close()


def labeled(values):
    pairs = {}
    for value in values:
        label, sep, path = value.partition("=")
        if not sep or not path or not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", label) or label in pairs:
            raise ValueError("use unique NAME=PATH entries with short ASCII names")
        pairs[label] = Path(path).resolve()
    return pairs


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("track", choices=EXAMPLES)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--model", action="append", default=[], metavar="NAME=PROFILE.json")
    parser.add_argument("--entry", action="append", default=[], metavar="NAME=CONTROLLER.py")
    parser.add_argument("--author-seconds", type=int, default=1800)
    parser.add_argument("--move-seconds", type=int, default=MOVE_SECONDS)
    args = parser.parse_args()
    profiles, sources = labeled(args.model), labeled(args.entry)
    entries = sorted(profiles.keys() | sources.keys())
    if profiles.keys() & sources.keys() or len(entries) < 2 or min(args.author_seconds, args.move_seconds) < 1:
        parser.error("supply at least two distinct entries and positive time budgets")
    if profiles:
        if version("harbor") != "0.23.0":
            raise ValueError("install Harbor 0.23.0")
        profiles = {name: load_profile(path) for name, path in profiles.items()}
    output = args.output.resolve()
    if output.is_relative_to(ROOT):
        parser.error("choose an output directory outside the repository")
    output.mkdir(mode=0o700, parents=True)
    draw = randbits(64)
    cases = official_cases(args.track, draw)
    schedule = [(pair, index) for a, b in combinations(entries, 2)
                for index in range(len(cases)) for pair in ((a, b), (b, a))]
    write_json(output / "schedule.json", {
        "track": args.track, "draw": draw, "cases": cases, "move_seconds": args.move_seconds,
        "matches": [{"entries": pair, "case_index": index} for pair, index in schedule],
    })
    image, dependencies_image = build_worker(output)
    provenance = {
        "open_spiel": version("open-spiel"), "worker_image": image,
        "schedule_sha256": sha256((output / "schedule.json").read_bytes()).hexdigest(),
        "controllers": {},
    }
    if profiles:
        task = output / "author-task"
        task_id = stage_author(task, args.track, args.author_seconds, args.move_seconds, dependencies_image)
        provenance["author_instruction_sha256"] = sha256((task / "instruction.md").read_bytes()).hexdigest()
        provenance["author_seconds"] = args.author_seconds
    controllers = output / "controllers"
    controllers.mkdir()
    for label in entries:
        if label in profiles:
            data, trial = author(output, task, task_id, label, profiles[label])
        else:
            data, trial = submission.read_controller(sources[label]), None
        compile(data, "controller.py", "exec")
        destination = controllers / f"{label}.py"
        destination.write_bytes(data)
        destination.chmod(0o444)
        provenance["controllers"][label] = {"sha256": sha256(data).hexdigest(), "author_trial": trial}
        write_json(output / "provenance.json", provenance)
    matches = []
    points = Counter(dict.fromkeys(entries, 0.0))
    for number, (pair, case) in enumerate(schedule, 1):
        directory = output / "matches" / f"{number:03d}"
        result = match(directory, image, pair, cases[case], args.move_seconds)
        matches.append({**result, "case_index": case, "artifacts": str(directory.relative_to(output))})
        points.update(dict(zip(pair, result["points"])))
    standings = [{"entry": label, "points": score, "rank": 1 + sum(v > score for v in points.values())}
                 for label, score in sorted(points.items(), key=lambda item: (-item[1], item[0]))]
    report = output / "league-report.json"
    write_json(report, {"track": args.track, "standings": standings, "matches": matches})
    print(report, flush=True)


if __name__ == "__main__":
    main()
