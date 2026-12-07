"""Export complete board snapshots from the trusted Santorini and Hive simulators."""
import asyncio
import base64
import logging
import subprocess
from pathlib import Path

from game_runtime import command


class GameSpectator:
    async def on_job_start(self, job):
        self.job_dir = Path(job.job_dir)
        self.directory = self.job_dir / "live"
        self.directory.mkdir(mode=0o700, exist_ok=True)
        self.stop = asyncio.Event()
        self.worker = asyncio.create_task(self._run())

    def _trials(self):
        for benchmark in ("santorini", "hive"):
            for trial in self.job_dir.glob(f"{benchmark}-*__*"):
                if trial.is_dir() and (trial / "config.json").is_file():
                    yield trial

    def _save(self, trial, frame):
        if not frame.startswith(b"\x89PNG\r\n\x1a\n") or not frame.endswith(b"\0\0\0\0IEND\xaeB`\x82"):
            return  # The recorder may still be writing this frame.
        target = self.directory / f"{trial}.png"
        if target.is_file() and target.read_bytes() == frame:
            return
        temporary = target.with_suffix(".tmp")
        temporary.write_bytes(frame)
        temporary.replace(target)

    def _sample(self):
        trials = {f"{trial.name.lower()}__env": trial.name for trial in self._trials()}
        if not trials:
            return
        columns = '{{.ID}}\t{{.Label "com.docker.compose.project"}}'
        containers = command(["docker", "ps", "--no-trunc", "--filter",
                              "label=com.docker.compose.service=sim", "--format", columns])
        for line in containers.splitlines():
            container, _, project = line.partition("\t")
            if project not in trials:
                continue
            try:
                encoded = command(["docker", "exec", container, "base64", "-w0", "/data/replay.last.png"])
                self._save(trials[project], base64.b64decode(encoded, validate=True))
            except subprocess.SubprocessError:
                continue  # Harbor may have removed the simulator before this read.

    async def _run(self):
        while not self.stop.is_set():
            try:
                await asyncio.to_thread(self._sample)
            except (OSError, subprocess.SubprocessError, ValueError):
                logging.getLogger(__name__).warning("Could not collect game spectator snapshots")
            try:
                await asyncio.wait_for(self.stop.wait(), timeout=0.5)
            except TimeoutError:
                pass

    async def on_job_end(self, job_result):
        self.stop.set()
        await self.worker
        for trial in self._trials():
            try:
                self._save(trial.name, (trial / "artifacts/data/replay.last.png").read_bytes())
            except FileNotFoundError:
                continue
