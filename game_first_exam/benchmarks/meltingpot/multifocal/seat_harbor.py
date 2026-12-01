"""Launch native Harbor trials for the independent seats of one match."""
from contextlib import suppress
from importlib.metadata import version
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import time

from author import HERE, JOB_DEFAULTS, load_profile
from match_profile import SEAT_BUILD_TIMEOUT, SEAT_EXECUTION_TIMEOUT, SEAT_STARTUP_TIMEOUT


NPM_AGENTS = {"claude-code": ("@anthropic-ai/claude-code", "claude"), "codex": ("@openai/codex", "codex")}
EVALUATION_OPTIONS = ("reasoning_effort", "max_turns", "max_budget_usd", "max_thinking_tokens")


def seat_profiles(mapping, count):
    if set(mapping) != set(range(count)):
        raise ValueError(f"expected one Harbor profile per seat, numbered 0 through {count - 1}")
    if version("harbor") != "0.23.0":
        raise ValueError("install Harbor 0.23.0 in the active Python environment")
    return {seat: load_profile(path) for seat, path in mapping.items()}


def seat_environment(mapping):
    return {**os.environ, **{target: os.environ[source] for target, source in mapping.items()}}


def freeze_seat_profiles(profiles, credentials):
    from dotenv import dotenv_values
    from harbor.agents.factory import AgentFactory
    from harbor.models.trial.config import AgentConfig

    # Harbor loads .env.local as a fallback. Resolve only the evaluation knobs
    # here and pass them explicitly so they match what the match digest binds.
    local = {key: value for key, value in dotenv_values(".env.local").items() if value is not None}
    effective = {}
    for seat, agent in profiles.items():
        cls = AgentFactory.get_agent_class_from_config(AgentConfig.model_validate(agent))
        fields = set(EVALUATION_OPTIONS).intersection(cls.options_model.model_fields) if cls.options_model else set()
        if not fields:
            effective[seat] = agent
            continue
        kwargs = dict(agent.get("kwargs", {}))
        options = cls.parse_options(kwargs, {**local, **seat_environment(credentials.get(seat, {}))})
        kwargs.update({key: getattr(options, key) for key in sorted(fields)})
        effective[seat] = {**agent, "kwargs": kwargs}
    return effective


def stage_seat_task(task, cli=None):
    (task / "environment").mkdir(parents=True)
    (task / "solution").mkdir()
    (task / "tests").mkdir()
    # Harbor's oracle re-opens the task and requires a verifier script even
    # when the job delegates match scoring to the independent simulator.
    (task / "tests/test.sh").write_text("#!/bin/sh\nexit 1\n")
    shutil.copyfile(HERE / "seat_instruction.md", task / "instruction.md")
    shutil.copyfile(HERE / "seat_client.py", task / "environment/seat_client.py")
    dockerfile = (HERE / "authoring/Dockerfile").read_text()
    dockerfile += "\nRUN pip install --no-cache-dir pillow==11.3.0\n"
    if cli:
        agent_name, pin = cli
        package, command = NPM_AGENTS[agent_name]
        dockerfile += f"\nRUN npm install -g {package}@{pin} && {command} --version\n"
        if agent_name == "codex":
            # Harbor reads the first version line. OverlayFS can put a Codex
            # temp-directory warning before that line in the merged output.
            dockerfile += (
                "RUN mv /usr/local/bin/codex /usr/local/bin/codex-real"
                " && printf '%s\\n' '#!/bin/sh'"
                " 'if [ \"$1\" = --version ]; then exec /usr/local/bin/codex-real \"$@\" 2>/dev/null; fi'"
                " 'exec /usr/local/bin/codex-real \"$@\"' > /usr/local/bin/codex"
                " && chmod 755 /usr/local/bin/codex\n"
            )
    (task / "environment/Dockerfile").write_text(
        dockerfile + f"\nENV CLEAN_UP_STARTUP_TIMEOUT={SEAT_STARTUP_TIMEOUT}\n"
        "COPY seat_client.py /app/seat_client.py\n"
    )
    (task / "task.toml").write_text(
        'schema_version = "1.3"\nartifacts = ["/app/output/"]\n'
        '[task]\nname = "embodied-first-exam/meltingpot-clean-up-seat"\n'
        '[metadata]\ntask_type = "trajectory"\n'
        f'[agent]\ntimeout_sec = {SEAT_EXECUTION_TIMEOUT}\nnetwork_mode = "allowlist"\n'
        'allowed_hosts = ["chatgpt.com", "*.chatgpt.com", "auth.openai.com", "api.openai.com", '
        '"*.openai.com", "api.anthropic.com", "*.anthropic.com", "openrouter.ai", '
        '"pypi.org", "files.pythonhosted.org", "deb.debian.org", "security.debian.org"]\n'
        f'[environment]\nbuild_timeout_sec = {SEAT_BUILD_TIMEOUT}\ncpus = 1\nmemory_mb = 1024\nstorage_mb = 2048\n'
    )
    solve = task / "solution/solve.sh"
    solve.write_text(
        "#!/bin/sh\nset -eu\ncd /app\npython - <<'PY'\n"
        "from random import Random\nfrom seat_client import SeatClient\n"
        "client = SeatClient()\nrng = Random(0)\nview = client.observe()\n"
        "while not view['done']:\n"
        "    view = client.step(rng.choice(view['observation']['actions']), view['step'])\n"
        "print(view['reason'], view['step'])\nPY\n"
    )
    solve.chmod(0o755)


class SeatJobs:
    def __init__(self, output, profiles, credentials, hosts):
        self.output = output
        self.credentials = credentials
        self.hosts = hosts
        self.processes = {}
        self.profiles = profiles
        self.jobs = output / "harbor"
        self.tasks = {}
        for seat, agent in profiles.items():
            pin = agent.get("kwargs", {}).get("version")
            cli = (agent["name"], pin) if agent["name"] in NPM_AGENTS and isinstance(pin, str) and re.fullmatch(
                r"\d+\.\d+\.\d+", pin
            ) else None
            task = output / (f"seat-task-{cli[0]}-{cli[1]}" if cli else "seat-task")
            if not task.exists():
                stage_seat_task(task, cli)
            self.tasks[seat] = task

    def start(self, seat, socket_dir):
        name = f"seat-{seat}"
        config = self.output / f"{name}.json"
        config.write_text(json.dumps({
            "tasks": [{"path": str(self.tasks[seat])}], "agents": [self.profiles[seat]], **JOB_DEFAULTS,
        }, indent=2))
        mounts = [{"type": "bind", "source": str(socket_dir), "target": "/peer", "read_only": True}]
        command = [sys.executable, "-m", "harbor.cli.main", "run", "-c", str(config),
                   "--jobs-dir", str(self.jobs), "--job-name", name, "--disable-verification",
                   "--mounts", json.dumps(mounts), "-y", "--quiet"]
        for host in self.hosts:
            command += ["--allow-agent-host", host]
        env = seat_environment(self.credentials.get(seat, {}))
        with (self.output / f"{name}-harbor.log").open("wb") as log:
            self.processes[seat] = subprocess.Popen(command, env=env, stdout=log, stderr=subprocess.STDOUT,
                                                    start_new_session=True)

    def wait_for_sim(self, simulator, evidence, timeout):
        ended = set()
        deadline = time.monotonic() + timeout
        while simulator.poll() is None:
            for seat, proc in self.processes.items():
                if seat not in ended and proc.poll() is not None:
                    trials = list((self.jobs / f"seat-{seat}").glob("*/result.json"))
                    status = json.loads(trials[0].read_bytes()) if len(trials) == 1 else {}
                    exception = (status.get("exception_info") or {}).get("exception_type")
                    if exception == "AgentTimeoutError":
                        reason = "action_timeout"
                    elif exception == "NonZeroAgentExitCodeError" and (status.get("agent_execution") or {}).get("finished_at"):
                        reason = "agent_finished"
                    elif proc.returncode or not status.get("finished_at") or exception:
                        reason = "seat_infrastructure"
                    else:
                        reason = "agent_finished"
                    marker = evidence / f"seat-{seat}.ended"
                    temporary = marker.with_suffix(".tmp")
                    temporary.write_text(reason)
                    temporary.replace(marker)
                    ended.add(seat)
            if time.monotonic() >= deadline:
                raise TimeoutError("Clean Up simulator did not finish before the outer deadline")
            time.sleep(.15)
        stdout, _ = simulator.communicate()
        if simulator.returncode != 0:
            raise RuntimeError("docker wait failed")
        return stdout.strip()

    def finish(self):
        deadline = time.monotonic() + 45
        for seat, proc in self.processes.items():
            with suppress(subprocess.TimeoutExpired):
                proc.wait(timeout=max(0, deadline - time.monotonic()))
        for proc in self.processes.values():
            if proc.poll() is None:
                with suppress(ProcessLookupError):
                    os.killpg(proc.pid, signal.SIGINT)
        deadline = time.monotonic() + 10
        for proc in self.processes.values():
            with suppress(subprocess.TimeoutExpired):
                proc.wait(timeout=max(0, deadline - time.monotonic()))
            if proc.poll() is None:
                with suppress(ProcessLookupError):
                    os.killpg(proc.pid, signal.SIGKILL)
                proc.wait()
        records = {}
        for seat, proc in self.processes.items():
            job = self.jobs / f"seat-{seat}"
            trials = list(job.glob("*/result.json"))
            records[str(seat)] = {
                "job": str(job.relative_to(self.output)),
                "trial": str(trials[0].relative_to(self.output)) if len(trials) == 1 else None,
                "exit_code": proc.returncode,
            }
        return records
