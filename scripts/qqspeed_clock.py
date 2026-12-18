"""Bridge Harbor's native agent timing into the trial's trusted program service."""

import asyncio
import json
import sys
from pathlib import Path

PLUGIN = "qqspeed_clock:QQSpeedClock"


async def publish(event, name, record):
    task = Path(event.config.task.path)
    if not (task / "tests/instance.json").is_file():
        return
    if (
        json.loads((task / "tests/instance.json").read_text()).get("program_protocol")
        != "qqspeed-program/1.0"
    ):
        return
    project = event.trial_name.lower() + "__env"
    lookup = await asyncio.create_subprocess_exec(
        "docker",
        "ps",
        "-q",
        "--filter",
        "label=com.docker.compose.project=" + project,
        "--filter",
        "label=com.docker.compose.service=sim",
        stdout=asyncio.subprocess.PIPE,
    )
    stdout, _ = await lookup.communicate()
    ids = stdout.decode().split()
    if lookup.returncode or len(ids) != 1:
        raise RuntimeError("program trial service lookup failed")
    proc = await asyncio.create_subprocess_exec(
        "docker",
        "exec",
        "-i",
        ids[0],
        "python3",
        "-c",
        "import os,sys; from pathlib import Path; p=Path(sys.argv[1]); "
        "q=p.with_suffix('.tmp'); q.write_bytes(sys.stdin.buffer.read()); os.replace(q,p)",
        "/data/" + name + ".json",
        stdin=asyncio.subprocess.PIPE,
    )
    await proc.communicate(json.dumps(record).encode())
    if proc.returncode:
        raise RuntimeError("program trial clock write failed")


class QQSpeedClock:
    async def on_job_start(self, job):
        if (
            job.config.n_attempts != 1
            or job.config.retry.max_retries != 0
            or job.config.is_regrade
        ):
            raise ValueError("QQSpeed requires one attempt without retry or regrading")
        self.directory = Path(job.job_dir).resolve()
        job.on_agent_started(self.start)
        job.on_agent_ended(self.end)

    async def start(self, event):
        await publish(event, "start", {"utc": event.timestamp.timestamp()})

    async def end(self, event):
        timing = event.result.agent_execution
        if timing is None or timing.finished_at is None:
            return
        # Harbor 0.23 emits AGENT_END inline from the agent phase's finally block,
        # before it records AgentTimeoutError / NonZeroAgentExitCodeError on the result.
        fault = sys.exc_info()[0]
        await publish(
            event,
            "end",
            {
                "trial": event.trial_name,
                "started": timing.started_at.timestamp(),
                "ended": timing.finished_at.timestamp(),
                "exception": fault.__name__ if fault else None,
            },
        )

    async def on_job_end(self, job_result):
        # Only trusted, already recorded trajectories are rendered here.
        import os
        import subprocess

        root = Path(__file__).resolve().parents[1]
        renderer = root / "game_first_exam/benchmarks/qqspeed/replay.py"
        for path in sorted(
            self.directory.glob("qqspeed-*__*/artifacts/data/recording.json")
        ):
            info = json.loads(path.read_text())
            if info.get("mp4") != "pending":
                continue
            try:
                args = [sys.executable, str(renderer), str(path.parent), "--video"]
                if os.getenv("QQSPEED_GPU") == "1":
                    args.append("--gpu")
                await asyncio.to_thread(subprocess.run, args, check=True)
            except Exception as exc:
                (path.parent / "video-error.txt").write_text(str(exc))
