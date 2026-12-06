"""Run one native Harbor authoring session with a private sparring socket."""
import asyncio
from base64 import b64decode
from contextlib import contextmanager
from importlib.metadata import version
import json
from math import ceil
from pathlib import Path
import shutil
from socketserver import StreamRequestHandler, UnixStreamServer
import subprocess
from tempfile import TemporaryDirectory
from threading import Lock, Thread
import time

from arena_client import LIMIT, REQUEST_LIMIT
from arena_runtime import HERE, dump, snapshot, stage_author
from competition_results import ARENA_PROFILE, CHARACTER, NATIVE_COACH


COACHES = {1: "coach-1", 2: "coach-2", 3: NATIVE_COACH}


def stage_coaches(root):
    coaches = {}
    for level in (1, 2):
        name = COACHES[level]
        directory = root / name
        directory.mkdir()
        shutil.copyfile(HERE / "arena_coach.py", directory / "controller.py")
        (directory / "level.txt").write_text(str(level))
        coaches[name] = directory
    return coaches


def unpack(files, root):
    if not isinstance(files, dict) or "controller.py" not in files or len(files) > 1024:
        raise ValueError("expected up to 1,024 files including controller.py")
    root.mkdir()
    total = 0
    for name, content in files.items():
        if (len(name) > 512 or "\\" in name or "\0" in name
                or any(part in ("", ".", "..") for part in name.split("/"))
                or not isinstance(content, str)):
            raise ValueError("invalid bundle path or content")
        try:
            data = b64decode(content, validate=True)
        except ValueError as error:
            raise ValueError("invalid file encoding") from error
        total += len(data)
        if total > LIMIT:
            raise ValueError("controller bundle exceeds 64 MiB")
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


class Training:
    def __init__(self, root, seconds, play, coaches):
        self.root = root
        self.seconds = seconds
        self.play = play
        self.coaches = coaches
        self.deadline = 0
        self.lock = Lock()
        self.attempts = 0
        self.passed = set()
        self.selected = None
        self.practice = root / "practice"
        self.practice.mkdir()

    async def start(self, _event):
        with self.lock:
            self.deadline = time.monotonic() + self.seconds

    async def stop(self, _event):
        with self.lock:
            self.deadline = 0

    def dispatch(self, request):
        if not isinstance(request, dict):
            raise ValueError("expected a command object")
        command = request.get("command")
        with self.lock:
            remaining = self.deadline - time.monotonic()
            if remaining <= 0:
                raise ValueError("training session is closed")
            if command == "time":
                return {"remaining_seconds": ceil(remaining)}
            if command == "submit":
                choice = request.get("practice_id")
                if type(choice) is not int or choice not in self.passed:
                    raise ValueError("select a completed practice_id")
                self.selected = choice
                dump(self.root / "selection.json", {"practice_id": choice})
                return {"accepted_practice_id": choice}
        if command == "spar":
            return self.spar(request, remaining)
        raise ValueError("unknown training command")

    def spar(self, request, remaining):
        level, side = request.get("level"), request.get("side")
        if type(level) is not int or level not in COACHES or side not in ("p1", "p2"):
            raise ValueError("use coach level 1, 2 or 3 and side p1 or p2")
        self.attempts += 1
        practice_id = self.attempts
        folder = self.practice / f"{practice_id:04d}"
        folder.mkdir()
        bundle = folder / "controller"
        unpack(request.get("files"), bundle)
        coach = COACHES[level]
        opponents = ("student", coach) if side == "p1" else (coach, "student")
        match = dict(track="rushdown", league="practice", character=CHARACTER,
                     p1=opponents[0], p2=opponents[1], game=practice_id)
        dump(folder / "match.json", match)
        setups = {"student": bundle}
        if coach in self.coaches:
            setups[coach] = self.coaches[coach]
        try:
            result = self.play(folder / "match", setups, match, timeout=min(120, remaining))
        except (ValueError, OSError, subprocess.SubprocessError) as error:
            log = folder / "match" / f"{side}-controller.log"
            detail = ""
            if log.is_file():
                with log.open("rb") as stream:
                    stream.seek(max(0, log.stat().st_size - 4096))
                    detail = stream.read(4096).decode(errors="replace")
            dump(folder / "failure.json", {"type": type(error).__name__, "error": str(error)})
            return {"error": "practice could not finish", "practice_id": practice_id, "controller_log": detail}
        _, hp1, hp2, frames = result["points"][0]
        hp, other = (hp1, hp2) if side == "p1" else (hp2, hp1)
        response = dict(practice_id=practice_id, level=level, side=side, hp=hp, coach_hp=other,
                        elapsed_frames=frames, outcome="win" if hp > other else "loss" if hp < other else "draw")
        dump(folder / "verified.json", result)
        dump(folder / "feedback.json", response)
        self.passed.add(practice_id)
        return response

    @contextmanager
    def listen(self, path):
        training = self

        class Handler(StreamRequestHandler):
            timeout = 10

            def handle(self):
                try:
                    raw = self.rfile.readline(REQUEST_LIMIT + 1)
                    if len(raw) > REQUEST_LIMIT:
                        raise ValueError("request exceeds the controller bundle limit")
                    response = training.dispatch(json.loads(raw))
                except (OSError, ValueError, RecursionError) as error:
                    response = {"error": str(error)}
                try:
                    self.wfile.write(json.dumps(response).encode() + b"\n")
                except OSError:
                    # A cancelled client cannot interrupt the trusted runner.
                    pass

        with UnixStreamServer(str(path), Handler) as server:
            path.chmod(0o666)
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                yield
            finally:
                server.shutdown()
                thread.join()


async def harbor_session(root, task, profile, socket_dir, training):
    from harbor.job import Job
    from harbor.models.job.config import JobConfig

    config = json.loads((task / "author-job.json").read_text())
    config.update(
        **profile, jobs_dir=root / "harbor", job_name="training",
        environment={"type": "docker", "mounts": [
            {"type": "bind", "source": str(socket_dir), "target": "/arena", "read_only": True},
        ]},
        verifier={"disable": True}, quiet=True,
    )
    job = await Job.create(JobConfig.model_validate(config))
    job.on_agent_started(training.start).on_agent_ended(training.stop)
    await job.run()


def train(root, resources, profile, seconds, play):
    if version("harbor") != "0.23.0":
        raise ValueError("install Harbor 0.23.0 in the active Python environment")
    agent = profile["agents"][0]
    codex_version = None
    if agent["name"] == "codex":
        kwargs = agent.setdefault("kwargs", {})
        codex_version = kwargs.setdefault("version", "0.167.1")
        kwargs["web_search"] = "disabled"
        config = kwargs.setdefault("config", {})
        config.setdefault("features", {}).update(apps=False, plugins=False, image_generation=False)
    elif agent["name"] == "claude-code":
        kwargs = agent.setdefault("kwargs", {})
        blocked = kwargs.get("disallowed_tools") or ""
        kwargs["disallowed_tools"] = ",".join(filter(None, (blocked, "WebSearch,WebFetch")))
    root.mkdir()
    task = root / "task"
    stage_author(task, resources, timeout=seconds, codex_version=codex_version)
    training = Training(root, seconds, play, stage_coaches(root))
    with TemporaryDirectory(prefix="ftg-coach-") as tmp:
        socket_dir = Path(tmp)
        with training.listen(socket_dir / "coach.sock"):
            asyncio.run(harbor_session(root, task, profile, socket_dir, training))
    trial, = (root / "harbor/training").glob("*/result.json")
    result = json.loads(trial.read_text())
    exception = (result.get("exception_info") or {}).get("exception_type")
    statuses = {None: "complete", "AgentTimeoutError": "deadline", "NonZeroAgentExitCodeError": "agent_error"}
    if exception not in statuses or not result.get("finished_at"):
        raise ValueError(f"Harbor training failed ({exception}); see {trial}")
    if training.selected is None:
        raise ValueError(f"no successful practice was submitted; see {trial}")
    source = training.practice / f"{training.selected:04d}" / "controller"
    hashes = snapshot(source, root / "submission")
    dump(root / "submission.json", {
        "profile": ARENA_PROFILE,
        "practice_id": training.selected,
        "seconds": seconds,
        "status": statuses[exception],
        "sha256": hashes,
        "model": {"agent": agent["name"], "model_name": agent.get("model_name"),
                  "agent_version": result["agent_info"]["version"],
                  "reasoning_effort": agent.get("kwargs", {}).get("reasoning_effort")},
        "trial": str(trial.relative_to(root)),
    })
