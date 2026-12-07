"""Run isolated ALE controller submissions within a native Harbor trial."""
import asyncio
from contextlib import ExitStack, contextmanager, suppress
import hashlib
import json
import os
from pathlib import Path
import shutil
from socketserver import StreamRequestHandler, UnixStreamServer
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Lock, Thread
import time
import tomllib
import uuid

from game_preflight import ATTEMPT_EVALUATION, validate_task

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "game_first_exam/benchmarks/ale"))
from submit import ATTEMPTS, MAX_SOURCE_BYTES, SECONDS
ISOLATION = [
    "--read-only", "--cap-drop=ALL", "--security-opt=no-new-privileges",
    "--tmpfs", "/tmp:rw,nosuid,nodev,size=64m", "--cpus=1", "--memory=1g",
    "--pids-limit=64", "--log-driver=local", "--log-opt=max-size=1m", "--log-opt=max-file=2",
]
READY = """\
import time
from urllib.error import URLError
from urllib.request import urlopen

for _ in range(100):
    try:
        with urlopen("http://127.0.0.1:8000/spec", timeout=1):
            break
    except URLError:
        time.sleep(0.1)
else:
    raise SystemExit("ALE simulator did not become ready")
"""


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def docker(*args, timeout=30, **kwargs):
    return subprocess.run(["docker", *map(str, args)], timeout=timeout, check=True, **kwargs)


def mount(source, target, read_only=True):
    suffix = ",readonly" if read_only else ""
    return ["--mount", f"type=bind,source={source},target={target}{suffix}"]


def remove(name):
    with suppress(OSError, subprocess.SubprocessError):
        docker("rm", "-f", name, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def logs(name, destination):
    with suppress(OSError, subprocess.SubprocessError), destination.open("wb") as log:
        docker("logs", name, stdout=log, stderr=subprocess.STDOUT)


def remaining(deadline):
    seconds = deadline - time.monotonic()
    if seconds <= 0:
        raise subprocess.TimeoutExpired("ALE session", 0)
    return seconds


def play(round_dir, images, seal, deadline):
    """Only the controller can use the game's loopback socket."""
    evidence = round_dir / "sim"
    evidence.mkdir()
    verdict = round_dir / "verifier"
    verdict.mkdir()
    nonce = uuid.uuid4().hex
    sim, controller = f"ale-attempt-{nonce}-sim", f"ale-attempt-{nonce}-controller"
    uid = f"{os.getuid()}:{os.getgid()}"
    status = "exited"
    exit_code = None
    try:
        docker("run", "-d", "--name", sim, *ISOLATION, "--network=none", f"--user={uid}",
               *mount(evidence, "/data", False), "-e", f"RCB_WALL_CLOCK_S={remaining(deadline)}",
               images["sim"], "python", "/srv/server.py", "--host", "127.0.0.1",
               timeout=min(30, remaining(deadline)), stdout=subprocess.DEVNULL)
        docker("exec", sim, "python", "-c", READY, timeout=min(15, remaining(deadline)))
        try:
            docker("run", "-d", "--name", controller, *ISOLATION, f"--network=container:{sim}",
                   "--user=65534:65534", "--workdir=/tmp", "-e", "PYTHONDONTWRITEBYTECODE=1",
                   "-e", "GAME_URL=http://127.0.0.1:8000",
                   *mount(round_dir / "controller.py", "/submission.py"),
                   images["controller"], "python", "-u", "/submission.py",
                   timeout=min(30, remaining(deadline)), stdout=subprocess.DEVNULL)
            exit_code = int(docker("wait", controller, timeout=remaining(deadline),
                                   capture_output=True, text=True).stdout.strip())
        except subprocess.TimeoutExpired:
            if time.monotonic() < deadline:
                raise
            status = "deadline"
        finally:
            # Stop the runner before sealing, even after the author exits.
            with suppress(OSError, subprocess.SubprocessError):
                docker("kill", controller, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            logs(controller, round_dir / "controller.log")
            remove(controller)
        docker("exec", sim, "sh", "-c", seal, timeout=40)
    finally:
        logs(sim, round_dir / "sim.log")
        remove(sim)
    with (round_dir / "verifier.log").open("wb") as log:
        docker("run", "--rm", "--network=none", *ISOLATION, f"--user={uid}",
               *mount(evidence, "/data"), *mount(verdict, "/logs/verifier", False),
               images["verifier"], "python", "/tests/grade.py", stdout=log, stderr=subprocess.STDOUT)
    outcome = json.loads((verdict / "metrics.json").read_text())
    with (round_dir / "controller.log").open("rb") as log:
        log.seek(max(0, log.seek(0, os.SEEK_END) - 4096))
        tail = log.read().decode(errors="replace")
    return {"primary_score": outcome["primary_score"], "native_return": outcome["return"],
            "steps": outcome["steps"], "reason": outcome["reason"], "controller_status": status,
            "controller_exit": exit_code, "controller_log_tail": tail}


class Session:
    def __init__(self, root, execute):
        self.root = root
        self.execute = execute
        self.deadline = None
        self.closed = False
        self.attempts = []
        self.lock = Lock()

    async def start(self, _event):
        self.deadline = time.monotonic() + SECONDS

    async def stop(self, _event):
        self.closed = True
        await asyncio.to_thread(self.seal)

    def seal(self):
        with self.lock:
            dump(self.root / "best-of-three.json", {
                "evaluation": ATTEMPT_EVALUATION, "attempts": self.attempts,
            })
            verified = [row for row in self.attempts if "primary_score" in row]
            if verified:
                best = max(verified, key=lambda row: row["primary_score"])
                final = self.root / "attempts" / f"attempt-{best['attempt']}" / "sim/final.json"
                shutil.copyfile(final, self.root / "final.json")

    def score(self):
        return max((row["primary_score"] for row in self.attempts if "primary_score" in row), default=0.0)

    def submit(self, source):
        with self.lock:
            return self._submit(source)

    def _submit(self, source):
        if self.closed or self.deadline is None or self.deadline <= time.monotonic():
            raise ValueError("authoring session is closed")
        if len(self.attempts) == ATTEMPTS:
            raise ValueError("all three attempts have been used")
        if not source or len(source) > MAX_SOURCE_BYTES:
            raise ValueError("controller.py must be 1 byte to 1 MiB")
        number = len(self.attempts) + 1
        folder = self.root / "attempts" / f"attempt-{number}"
        folder.mkdir(parents=True)
        frozen = folder / "controller.py"
        frozen.write_bytes(source)
        frozen.chmod(0o444)
        row = {"attempt": number, "controller_sha256": hashlib.sha256(source).hexdigest()}
        self.attempts.append(row)
        dump(folder / "attempt.json", row)
        try:
            row.update(self.execute(folder, self.deadline))
        except (OSError, subprocess.SubprocessError, ValueError, KeyError) as error:
            row["error"] = "execution infrastructure failed"
            dump(folder / "infrastructure.json", {"type": type(error).__name__, "detail": str(error)})
        dump(folder / "attempt.json", row)
        return {**row, "attempts_remaining": ATTEMPTS - number, "best_score": self.score()}

    @contextmanager
    def listen(self, path):
        session = self

        class Handler(StreamRequestHandler):
            timeout = 10

            def handle(self):
                try:
                    result = session.submit(self.rfile.read(MAX_SOURCE_BYTES + 1))
                except (OSError, ValueError) as error:
                    result = {"error": str(error)}
                with suppress(OSError):
                    self.wfile.write(json.dumps(result).encode() + b"\n")

        # ponytail: one synchronous request at a time, one author per session.
        with UnixStreamServer(str(path), Handler) as server:
            path.chmod(0o666)
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                yield
            finally:
                server.shutdown()
                thread.join()


def build_images(source, directory):
    images = {}
    for label, context in (("sim", source / "environment/sim"), ("controller", source / "environment"),
                           ("verifier", source / "tests")):
        iid = directory / f"{label}.iid"
        with (directory / f"build-{label}.log").open("wb") as log:
            docker("build", "--platform=linux/amd64", "--iidfile", iid, context,
                   timeout=1200, stdout=log, stderr=subprocess.STDOUT)
        images[label] = iid.read_text().strip()
    return images


class ALEAttempts:
    async def on_job_start(self, job):
        self.sessions = {}
        self.cleanup = ExitStack()
        tasks = []
        for entry in job.config.tasks:
            if entry.path is None:
                continue
            task = Path(entry.path).resolve()
            config = tomllib.loads((task / "task.toml").read_text())
            meta = config["metadata"]
            if meta.get("evaluation") == ATTEMPT_EVALUATION:
                tasks.append((task, meta))
        if not tasks:
            return
        if (len(job.config.agents) != 1 or job.config.n_attempts != 1
                or job.config.retry.max_retries != 0 or job.config.verifier.disable
                or job.config.environment.type not in (None, "docker")
                or job.config.timeout_multiplier != 1
                or job.config.agent_timeout_multiplier not in (None, 1)):
            raise ValueError("ALE attempts require local Docker, one author per task, verification and the frozen deadline")
        paths = [task for task, _ in tasks]
        if len(paths) != len(set(paths)):
            raise ValueError("duplicate ALE task")
        try:
            for task, meta in tasks:
                if not (task.parent / ".prepared-games").is_file():
                    raise ValueError("stage ALE attempts through the Game Exam launcher")
                validate_task({"name": task.name, "benchmark": meta["simulator"], "family": meta["family"]}, task)
                directory = task.parent / f"{task.name}.attempts"
                directory.mkdir(mode=0o700)
                (directory / "attempts").mkdir()
                images = await asyncio.to_thread(build_images, task, directory)
                dump(directory / "images.json", images)
                seal = ("kill -USR1 $(cat /data/server.pid); "
                        "i=0; while [ ! -f /data/collection.ready ] && [ $i -lt 30 ]; "
                        "do sleep 1; i=$((i+1)); done; test -f /data/collection.ready")
                def execute(folder, deadline, images=images):
                    return play(folder, images, seal, deadline)
                session = self.sessions[task] = Session(directory, execute)
                # Linux's pathname socket address has a 108-byte limit.
                short = Path(self.cleanup.enter_context(TemporaryDirectory(prefix="game-ale-"))) / "wire"
                short.symlink_to(directory, target_is_directory=True)
                self.cleanup.enter_context(session.listen(short / "attempt.sock"))
        except BaseException:
            self.cleanup.close()
            raise
        job.on_agent_started(self.start).on_agent_ended(self.stop)

    def for_trial(self, event):
        path = event.config.task.path
        return self.sessions.get(Path(path).resolve()) if path else None

    async def start(self, event):
        if session := self.for_trial(event):
            await session.start(event)

    async def stop(self, event):
        if session := self.for_trial(event):
            await session.stop(event)

    async def on_job_end(self, _result):
        await asyncio.to_thread(self.cleanup.close)
