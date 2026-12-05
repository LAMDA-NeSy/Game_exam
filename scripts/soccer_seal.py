"""Freeze a Soccer Arena submission at Harbor's agent-end event."""
import asyncio
import json
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "game_first_exam/benchmarks/soccer-arena"))
from submission import parse_archive, sha

PLUGIN = "soccer_seal:SoccerSeal"


async def command(*args):
    process = await asyncio.create_subprocess_exec(
        "docker", *args, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    try:
        stdout, stderr = await asyncio.wait_for(process.communicate(), 20)
    except TimeoutError:
        process.kill()
        await process.wait()
        raise
    return process.returncode, stdout, stderr


async def freeze(container):
    code, _, _ = await command("pause", container)
    if code:
        raise RuntimeError("could not freeze the agent container")
    try:
        process = await asyncio.create_subprocess_exec(
            "docker", "cp", f"{container}:/app/output/submission/brain.js", "-",
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        try:
            raw = await asyncio.wait_for(process.stdout.readexactly(100001), 10)
        except asyncio.IncompleteReadError as exc:
            raw = exc.partial
        except TimeoutError:
            process.kill()
            await process.wait()
            raise
        if len(raw) > 100000:
            process.kill()
            await process.wait()
            return "no_entry", None
        _, stderr = await asyncio.wait_for(process.communicate(), 10)
        if process.returncode:
            if b"Could not find the file" in stderr or b"No such file" in stderr:
                return "no_entry", None
            raise RuntimeError("Docker could not collect the submission")
        try:
            return "sealed", parse_archive(raw)
        except (ValueError, tarfile.TarError):
            return "no_entry", None
    finally:
        code, _, _ = await command("unpause", container)
        if code:
            raise RuntimeError("could not resume Harbor teardown")


class SoccerSeal:
    async def on_job_start(self, job):
        self.job = Path(job.job_dir)
        job.on_agent_ended(self.seal)

    async def seal(self, event):
        task = Path(event.config.task.path)
        if task.parent.name != "soccer-arena" and not task.name.startswith("soccer-arena-"):
            return
        instance = task / "tests/instance.json"
        if json.loads(instance.read_text()).get("program_protocol") != "soccer-arena-program/1.0":
            return
        destination = self.job / "soccer-sealed" / event.trial_name
        destination.mkdir(parents=True, exist_ok=False, mode=0o700)
        project = event.trial_name.lower() + "__env"
        try:
            if sys.exc_info()[0] is not None and sys.exc_info()[0].__name__ != "AgentTimeoutError":
                raise RuntimeError("agent execution failed before collection")
            rc, raw, _ = await command("ps", "-q",
                "--filter", "label=com.docker.compose.project=" + project,
                "--filter", "label=com.docker.compose.service=main")
            containers = raw.decode().split()
            if rc or len(containers) != 1:
                raise RuntimeError("expected exactly one running trial container")
            status, source = await freeze(containers[0])
            if source is not None:
                (destination / "brain.js").write_bytes(source)
            record = {"status": status, "source_sha256": sha(source) if source else None}
        except (OSError, RuntimeError, TimeoutError) as exc:
            record = {"status": "infrastructure_error", "reason": str(exc)}
        timing = event.result.agent_execution
        record.update(task=task.name, trial=event.trial_name, instance_sha256=sha(instance.read_bytes()),
            started_at=timing.started_at.isoformat(), finished_at=timing.finished_at.isoformat())
        pending = destination / "submission.json.tmp"
        pending.write_text(json.dumps(record, indent=2) + "\n")
        pending.replace(destination / "submission.json")

    async def on_job_end(self, job_result):
        pass
