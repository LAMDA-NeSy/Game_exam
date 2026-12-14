"""Open the formal-match clock when Harbor is ready to invoke the model."""
import os
from pathlib import Path


class SoccerLiveStart:
    async def on_job_start(self, job):
        job.on_agent_started(self.kickoff)
        job.on_agent_ended(self.end)

    async def kickoff(self, event):
        Path(os.environ["SOCCER_KICKOFF_FILE"]).touch(exist_ok=False)

    async def end(self, event):
        Path(os.environ["SOCCER_AGENT_END_FILE"]).touch(exist_ok=False)

    async def on_job_end(self, result):
        pass
