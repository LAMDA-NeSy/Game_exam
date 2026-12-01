"""Add an atomic, read-only spectator snapshot to the standard Jericho service."""
import json
import logging
import time
from base64 import b64encode

import server


class SpectatedGame(server.Game):
    _action = None
    _snapshot = None

    def submit(self, body):
        self._action = body.get("action") if isinstance(body, dict) else None
        try:
            return super().submit(body)
        finally:
            self._action = None

    def capture_observation(self):
        super().capture_observation()
        reward = None if self.steps == 0 else self.reward - (self._snapshot or {}).get("return", 0)
        frame = self.output / "replay.last.png"
        png = None
        if not self.recorder.error:
            try:
                png = b64encode(frame.read_bytes()).decode("ascii")
            except OSError:
                pass  # Text and scoring remain available if rendering has no frame.
        self._snapshot = {
            "step": self.steps,
            "action": self._action,
            "reward": reward,
            "return": self.reward,
            "score": self.adapter.info["score"],
            "max_score": self.adapter.max_score,
            "feedback": self._observation["feedback"],
            "frame_png_base64": png,
        }
        if not self.terminated and not self.truncated:
            self._publish()

    def _seal(self, reason, success, metrics, error=None):
        super()._seal(reason, success, metrics, error)
        self._publish()

    def _publish(self):
        data = {
            "schema": "jericho-live/1.0",
            "env_id": self.instance["env_id"],
            "updated_at": time.time(),
            "done": self.final is not None,
            "final_steps": self.final["steps"] if self.final else None,
            "reason": self.final["reason"] if self.final else None,
            "success": self.final["success"] if self.final else None,
            "observation": self._snapshot,
        }
        target = self.output / "spectator.json"
        temporary = target.with_suffix(".tmp")
        try:
            temporary.write_text(json.dumps(data, allow_nan=False), encoding="utf-8")
            temporary.replace(target)
        except OSError:
            logging.getLogger(__name__).warning("Could not publish a Jericho spectator snapshot")


if __name__ == "__main__":
    # Use the pinned shared entry point with its own CLI, timers and collection hooks.
    server.Game = SpectatedGame
    server.main()
