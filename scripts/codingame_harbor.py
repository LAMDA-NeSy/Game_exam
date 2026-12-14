"""Harbor lifecycle hook that seals a CodinGame author container before collection."""
import asyncio
import json
from pathlib import Path
import time

from harbor.environments.docker.docker import _sanitize_docker_compose_project_name


async def docker(*args):
    process = await asyncio.create_subprocess_exec(
        "docker", *args, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
    )
    stdout, stderr = await process.communicate()
    if process.returncode:
        raise RuntimeError(f"Could not seal CodinGame author container: {stderr.decode().strip()}")
    return stdout.decode().splitlines()


class SubmissionCutoff:
    async def on_job_start(self, job):
        self.job_dir = Path(job.job_dir)
        self.sessions = {}
        job.on_agent_started(self.start)
        job.on_agent_ended(self.finish)
        job.on_trial_cancelled(self.finish)

    async def start(self, event):
        if not event.task_name.rsplit("/", 1)[-1].startswith("codingame-"):
            raise ValueError("SubmissionCutoff supports CodinGame tasks only")
        project = _sanitize_docker_compose_project_name(event.trial_name + "__env")
        ids = await docker("ps", "-q", "--filter", f"label=com.docker.compose.project={project}",
                           "--filter", "label=com.docker.compose.service=main")
        if len(ids) != 1:
            raise RuntimeError("Expected one running author container for this Harbor trial")
        override = event.config.agent.override_timeout_sec
        budget = min(600.0, override) if override is not None else 600.0
        state = {"container": ids[0], "began": time.monotonic(), "stop": None, "budget": budget}
        self.sessions[event.trial_name] = state
        state["timer"] = asyncio.create_task(self.watch(event.trial_name, state, budget))

    async def watch(self, name, state, budget):
        # Allow the engine to acknowledge termination within the declared budget.
        await asyncio.sleep(max(0, budget - 2))
        await self.seal(name, state, "deadline")

    async def seal(self, name, state, reason):
        if state["stop"] is None:
            state["stop"] = asyncio.create_task(self.stop(name, state, reason))
        await asyncio.shield(state["stop"])

    async def stop(self, name, state, reason):
        elapsed = round(time.monotonic() - state["began"], 3)
        await docker("kill", "--signal", "KILL", state["container"])
        stopped = round(time.monotonic() - state["began"], 3)
        evidence = self.job_dir / name / "codingame-cutoff.json"
        evidence.write_text(json.dumps({"trial": name, "reason": reason, "elapsed_s": elapsed,
                                        "stopped_s": stopped, "budget_s": state["budget"],
                                        "container": state["container"]}, indent=2) + "\n")

    async def finish(self, event):
        state = self.sessions.pop(event.trial_name, None)
        if state is None:
            return
        await self.seal(event.trial_name, state, "agent_end")
        state["timer"].cancel()
        await asyncio.gather(state["timer"], return_exceptions=True)

    async def on_job_end(self, _result):
        # Cancellation normally emits a trial hook. Seal any remaining author
        # before Harbor tears down the job even if that hook was skipped.
        for name, state in self.sessions.items():
            await self.seal(name, state, "job_end")
            state["timer"].cancel()
            await asyncio.gather(state["timer"], return_exceptions=True)
        self.sessions.clear()
