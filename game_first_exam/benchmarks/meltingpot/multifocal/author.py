"""Run the native Harbor controller-authoring task and bind its verified artifact."""
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import shutil
import subprocess
import sys

from submission import read_controller

HERE = Path(__file__).resolve().parent
TASK_NAME = "meltingpot-clean-up-controller-authoring"
TASK_ID = f"embodied-first-exam/{TASK_NAME}"
BASE = "docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db"
JOB_DEFAULTS = {"n_attempts": 1, "n_concurrent_trials": 1, "retry": {"max_retries": 0}}


def load_profile(path):
    from harbor.agents.factory import AgentFactory

    profile = json.loads(path.read_text())
    if (not isinstance(profile, dict) or set(profile) - {"agents", *JOB_DEFAULTS}
            or any(profile.get(key, value) != value for key, value in JOB_DEFAULTS.items())):
        raise ValueError("expected a single Harbor agent profile with no job or retry overrides")
    agents = profile.get("agents")
    if not isinstance(agents, list) or len(agents) != 1 or not isinstance(agents[0], dict):
        raise ValueError("expected exactly one native Harbor agent")
    agent = agents[0]
    if (set(agent) - {"name", "model_name", "kwargs"} or agent.get("name") not in AgentFactory.registered_names()
            or not isinstance(agent.get("model_name", ""), str) or not isinstance(agent.get("kwargs", {}), dict)):
        raise ValueError("expected a built-in Harbor agent with name, optional model_name and kwargs")
    return agent


def stage_task(task):
    (task / "environment").mkdir(parents=True)
    (task / "tests").mkdir()
    (task / "solution").mkdir()
    shutil.copyfile(HERE / "authoring/instruction.md", task / "instruction.md")
    shutil.copyfile(HERE / "authoring/Dockerfile", task / "environment/Dockerfile")
    shutil.copyfile(HERE / "submission.py", task / "tests/submission.py")
    shutil.copyfile(HERE / "reference.py", task / "solution/controller.py")
    (task / "task.toml").write_text(
        f'schema_version = "1.3"\nartifacts = ["/app/output/controller.py"]\n'
        f'[task]\nname = "{TASK_ID}"\n'
        '[metadata]\ntask_type = "policy"\n'
        '[agent]\ntimeout_sec = 600\nnetwork_mode = "public"\n'
        '[environment]\nbuild_timeout_sec = 1200\ncpus = 1\nmemory_mb = 1024\nstorage_mb = 2048\n'
        '[verifier]\ntimeout_sec = 60\nenvironment_mode = "separate"\nnetwork_mode = "no-network"\n')
    (task / "tests/Dockerfile").write_text(f"FROM {BASE}\nCOPY test.sh submission.py /tests/\n")
    test = task / "tests/test.sh"
    test.write_text("#!/bin/sh\nset -eu\npython /tests/submission.py\n")
    test.chmod(0o755)
    solve = task / "solution/solve.sh"
    solve.write_text("#!/bin/sh\nset -eu\ncp /solution/controller.py /app/output/controller.py\n")
    solve.chmod(0o755)


def verified_submission(job, agent):
    trials = list(job.glob("*/result.json"))
    if len(trials) != 1:
        raise ValueError(f"expected one Harbor authoring trial in {job}")
    trial_result, = trials
    result = json.loads(trial_result.read_text())
    rewards = (result.get("verifier_result") or {}).get("rewards") or {}
    if (result.get("task_name") != TASK_ID or result.get("exception_info") is not None
            or not result.get("finished_at") or result.get("verifier_environment_mode") != "separate"
            or (result.get("agent_info") or {}).get("name") != agent or rewards.get("reward") != 1):
        raise ValueError(f"Harbor authoring did not produce a verified controller. See {trial_result}")
    trial = trial_result.parent
    artifact = trial / "artifacts/app/output/controller.py"
    for parent in (artifact.parent, artifact.parent.parent, trial / "artifacts"):
        if parent.is_symlink():
            raise ValueError("unexpected symlink in Harbor artifact path")
    digest = hashlib.sha256(read_controller(artifact)).hexdigest()
    if digest != (trial / "verifier/controller.sha256").read_text().strip():
        raise ValueError("collected controller does not match Harbor verifier digest")
    return artifact, digest, trial_result


def author(output, profile_path):
    if version("harbor") != "0.23.0":
        raise ValueError("install Harbor 0.23.0 in the current Python environment")
    agent = load_profile(profile_path)
    output.mkdir(mode=0o700, parents=True)
    task = output / TASK_NAME
    stage_task(task)
    jobs = output / "harbor"
    job = jobs / "author"
    config = output / "author-job.json"
    config.write_text(json.dumps({
        "tasks": [{"path": str(task)}], "agents": [agent], **JOB_DEFAULTS,
    }, indent=2) + "\n")
    subprocess.run([sys.executable, "-m", "harbor.cli.main", "run", "-c", str(config),
                    "--jobs-dir", str(jobs), "--job-name", "author", "-y", "--quiet"], check=True)
    artifact, digest, trial = verified_submission(job, agent["name"])
    records = (job / "config.json", job / "lock.json", job / "result.json", trial)
    return artifact, {
        "controller_sha256": digest,
        "agent": agent["name"],
        "records_sha256": {
            str(path.relative_to(output)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in records
        },
        "instruction_sha256": hashlib.sha256((task / "instruction.md").read_bytes()).hexdigest(),
    }
