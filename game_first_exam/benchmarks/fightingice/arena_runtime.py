"""Host-side setup and isolated execution for FightingICE Arena."""
from contextlib import ExitStack
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile
import uuid
import zipfile

from arena_client import LIMIT
from competition_results import CHARACTER, match_round_count


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
RELEASES = [
    ("DareFightingICE-7.1.zip", "510752a69a097b767677d3911b1407d6a08a721dad4faf2cb5b7a19b988f1c62"),
    ("resource-7.1.zip", "386fd713f901db00583054528ccfbce315953c157dc16231c4367416d86dce53"),
]
BASE = "docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db"


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def outside_checkout(path):
    path = path.resolve()
    if path.is_relative_to(REPO):
        raise ValueError("place generated contexts and results outside the repository")
    return path


def install(destination, archives):
    for path, (name, digest) in zip(archives, RELEASES, strict=True):
        if sha(path) != digest:
            raise ValueError(f"official {name} SHA256 mismatch")
    destination.mkdir()
    for path, prefix in zip(archives, ("FightingICE7.1", ""), strict=True):
        with zipfile.ZipFile(path) as bundle:
            for member in bundle.infolist():
                relative = Path(member.filename)
                if relative.is_absolute() or ".." in relative.parts or stat.S_ISLNK(member.external_attr >> 16):
                    raise ValueError("unsupported member in pinned archive")
                if prefix:
                    relative = relative.relative_to(prefix)
                if member.is_dir():
                    continue
                if not relative.parts or relative.parts[0] not in {"data", "lib", "FightingICE.jar"}:
                    continue
                target = destination / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                with target.open("xb") as out, bundle.open(member) as source:
                    shutil.copyfileobj(source, out)


def snapshot(source, target=None):
    """Hash plain controller files, optionally copying them into a frozen bundle."""
    if source.is_symlink() or not source.is_dir():
        raise ValueError("expected a controller directory, not a symlink")
    hashes, total = {}, 0
    if target is not None:
        target.mkdir()
    for folder, dirs, files in source.walk():
        if any((folder / name).is_symlink() for name in dirs):
            raise ValueError("symlinks are not permitted in a controller bundle")
        for name in sorted(files):
            path = folder / name
            info = path.lstat()
            if not stat.S_ISREG(info.st_mode):
                raise ValueError("controller bundles may contain only regular files")
            total += info.st_size
            if total > LIMIT or len(hashes) >= 1024:
                raise ValueError("controller exceeds the Game Exam artifact limit")
            relative = path.relative_to(source)
            if target is not None:
                output = target / relative
                output.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, output)
                path = output
            hashes[relative.as_posix()] = sha(path)
    if "controller.py" not in hashes:
        raise ValueError("missing controller.py")
    return hashes


def public_tables(resources, destination):
    if sha(resources) != RELEASES[1][1]:
        raise ValueError("official resource-7.1.zip SHA256 mismatch")
    character_dir = destination / CHARACTER
    character_dir.mkdir(parents=True)
    with zipfile.ZipFile(resources) as bundle:
        for name in ("Motion.csv", "gSetting.txt"):
            (character_dir / name).write_bytes(bundle.read(f"data/characters/{CHARACTER}/{name}"))


def dump(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


def mount(source, target, readonly=True):
    if "," in str(source):
        raise ValueError("Docker bind paths may not contain commas")
    return ["--mount", f"type=bind,src={source},dst={target}" + (",readonly" if readonly else "")]


def docker(*args, **kwargs):
    return subprocess.run(["docker", *args], check=True, **kwargs)


def run_match(output, setup, engine, public, image, match, *, timeout=340):
    match_round_count(match)
    output.mkdir()
    prefix = "game-exam-ftg-" + uuid.uuid4().hex[:12]
    isolated = ["--network", "none", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
                "--user", f"{os.getuid()}:{os.getgid()}", "--read-only",
                "--pids-limit", "128", "--memory", "1g", "--cpus", "1",
                "--log-driver", "local", "--log-opt", "max-size=2m", "--log-opt", "max-file=2"]
    trusted_mounts = mount(engine, "/install") + mount(output, "/evidence", False)
    (output / "engine").mkdir()
    trusted_mounts += mount(output / "engine", "/engine", False)
    bridges = {}
    with tempfile.TemporaryDirectory(prefix="ftg-wire-") as temp, ExitStack() as cleanup:
        for side, name in enumerate((match["p1"], match["p2"]), 1):
            if name not in setup:
                continue
            directory = Path(temp) / str(side)
            directory.mkdir()
            bridges[side] = f"/p{side}/play.sock"
            trusted_mounts += mount(directory, f"/p{side}", False)
            worker = f"{prefix}-p{side}"
            cleanup.callback(subprocess.run, ["docker", "rm", "-f", worker],
                             check=False, capture_output=True, timeout=15)
            docker("run", "-d", "--name", worker, *isolated, "--tmpfs", "/tmp:rw,nosuid,nodev,noexec",
                   *mount(directory, "/wire"), *mount(setup[name], "/submission"),
                   *mount(public, "/app/moves"), "-e", "PYTHONPATH=/submission",
                   image, "python", "/bridge/competition_wire.py", "/wire/play.sock", str(side),
                   stdout=subprocess.DEVNULL, timeout=30)
        trusted = f"{prefix}-engine"
        cleanup.callback(subprocess.run, ["docker", "rm", "-f", trusted],
                         check=False, capture_output=True, timeout=15)
        try:
            # Include the flag for resumable tournaments pinned to earlier images.
            spec = json.dumps(dict(match=match, bridges=bridges, audio=False))
            docker("run", "--name", trusted, *isolated, "--tmpfs", "/tmp:rw,nosuid,nodev,exec",
                   "-e", "HOME=/tmp", "-e", "XDG_CACHE_HOME=/tmp/cache", *trusted_mounts,
                   image, "python", "/bridge/competition_match.py", spec, timeout=timeout)
            exits = {}
            for side in bridges:
                try:
                    exits[side] = int(docker("wait", f"{prefix}-p{side}", capture_output=True, timeout=5).stdout)
                except subprocess.TimeoutExpired:
                    if match["league"] != "arena":
                        raise
                    exits[side] = 124
            if match["league"] == "arena":
                dump(output / "controller-exits.json", exits)
            elif any(exits.values()):
                raise ValueError("player controller failed")
        finally:
            for side in bridges:
                with (output / f"p{side}-controller.log").open("wb") as log:
                    docker("logs", f"{prefix}-p{side}", stdout=log, stderr=subprocess.STDOUT, timeout=15)
    assessed = docker("run", "--rm", *isolated, *mount(output, "/evidence"), image,
                      "python", "/bridge/competition_results.py", "/evidence", json.dumps(match),
                      capture_output=True, text=True, timeout=30)
    return json.loads(assessed.stdout)


def stage_author(output, resources=None, *, timeout, codex_version=None):
    if codex_version is not None and not re.fullmatch(r"\d+\.\d+\.\d+", codex_version):
        raise ValueError("use an exact installed Codex version such as 0.167.1")
    output.mkdir(parents=True)
    (output / "environment").mkdir()
    (output / "tests").mkdir()
    instruction = (HERE / "arena_task/instruction.md").read_text().replace(
        "**1800 second**", f"**{timeout} second**", 1)
    (output / "instruction.md").write_text(instruction)
    shutil.copyfile(HERE / "arena_client.py", output / "environment/arena_client.py")
    shutil.copyfile(HERE / "requirements.txt", output / "environment/requirements.txt")
    if resources:
        public_tables(resources, output / "environment/moves")
    (output / "task.toml").write_text(
        'schema_version = "1.3"\nartifacts = ["/app/output/"]\n'
        '[task]\nname = "embodied-first-exam/fightingice-controller-authoring"\n'
        '[metadata]\ntask_type = "policy"\n'
        f'[agent]\ntimeout_sec = {timeout}\nnetwork_mode = "allowlist"\nallowed_hosts = []\n'
        '[verifier]\nenvironment_mode = "separate"\nnetwork_mode = "no-network"\n')
    (output / "environment/Dockerfile").write_text(
        f"FROM {BASE}\n"
        "RUN sed -i 's|http://deb.debian.org|https://deb.debian.org|g' /etc/apt/sources.list.d/debian.sources"
        " && apt-get -o Acquire::Retries=3 update && apt-get -o Acquire::Retries=3 install"
        " -y --no-install-recommends bash curl git nodejs npm ca-certificates && rm -rf /var/lib/apt/lists/*\n"
        "COPY requirements.txt /tmp/requirements.txt\n"
        "RUN pip install --timeout 90 --retries 5 --no-deps -r /tmp/requirements.txt && pip check && mkdir -p /app/output\n"
        + (f"RUN npm install -g @openai/codex@{codex_version} && npm cache clean --force\n"
           if codex_version else "")
        + ("COPY moves /app/moves\n" if resources else "")
        + "COPY arena_client.py /app/arena_client.py\nWORKDIR /app\n")
    (output / "tests/Dockerfile").write_text(f"FROM {BASE}\nCOPY test.sh /tests/\n")
    verifier = output / "tests/test.sh"
    verifier.write_text(
        '#!/bin/bash\nset -eu\n'
        'if test -f /app/output/controller.py && test ! -L /app/output/controller.py'
        ' && PYTHONPYCACHEPREFIX=/tmp/author-cache python -m py_compile /app/output/controller.py; then\n'
        '  echo 1 > /logs/verifier/reward.txt\nelse\n  echo 0 > /logs/verifier/reward.txt\nfi\n')
    verifier.chmod(0o755)
    dump(output / "author-job.json", {"tasks": [{"path": str(output.resolve())}],
                                      "n_attempts": 1, "n_concurrent_trials": 1,
                                      "retry": {"max_retries": 0}})


def load_model_profile(path):
    profile = json.loads(path.read_text())
    if (not isinstance(profile, dict) or set(profile) - {"agents", "n_attempts", "n_concurrent_trials", "retry"}
            or profile.get("n_attempts", 1) != 1 or profile.get("n_concurrent_trials", 1) != 1
            or profile.get("retry", {"max_retries": 0}) != {"max_retries": 0}):
        raise ValueError(f"{path}: expected a single-agent profile with no job overrides or retries")
    agents = profile.get("agents")
    if not isinstance(agents, list) or len(agents) != 1 or not isinstance(agents[0], dict):
        raise ValueError(f"{path}: expected exactly one Harbor agent")
    agent = agents[0]
    if (set(agent) - {"name", "model_name", "kwargs", "extra_allowed_hosts"} or not agent.get("name")
            or not isinstance(agent["name"], str) or not isinstance(agent.get("kwargs", {}), dict)
            or not isinstance(agent.get("model_name", ""), str)):
        raise ValueError(f"{path}: use a native Harbor agent with name, model_name and optional kwargs")
    hosts = agent.get("extra_allowed_hosts", [])
    if not isinstance(hosts, list) or any(
        not isinstance(host, str) or not re.fullmatch(r"[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+", host)
        for host in hosts
    ):
        raise ValueError(f"{path}: list exact model API hostnames in extra_allowed_hosts")
    return {"agents": [agent]}


def load_native_profile(path):
    from harbor.agents.factory import AgentFactory

    profile = load_model_profile(path)
    if profile["agents"][0]["name"] not in AgentFactory.registered_names():
        raise ValueError(f"{path}: expected a built-in Harbor agent name")
    return profile
