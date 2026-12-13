"""Run the pinned Sky Isles simulation using one synchronous decision at a time."""

import copy
import json
from pathlib import Path
import subprocess

from contracts import Capabilities, Transition
from encoding import state_hash
from metric_rules import GOALS
from spectator import draw

ENGINE = Path(__file__).with_name("engine.mjs")
HEADINGS = "wait N NNE NE ENE E ESE SE SSE S SSW SW WSW W WNW NW NNW".split()
ACTIONS = [h + button for h in HEADINGS for button in ("", "+jump", "+hold")] + ["ring"]


class Adapter:
    def __init__(self, instance, assets=None):
        self.family = instance["family"]
        self.limit = instance["max_steps"]
        self.goal = GOALS[self.family]
        self.steps = 0
        self.notes = []
        self.proc = subprocess.Popen(["node", str(ENGINE)], text=True, stdin=subprocess.PIPE,
                                     stdout=subprocess.PIPE)
        try:
            self.state = json.loads(self.proc.stdout.readline())
            self.chart = self.state.pop("map")
        except Exception:
            self.close()
            raise

    def spec(self):
        return {"adapter_version": "1.0.0", "capabilities": Capabilities(False, "enum").to_dict(),
                "action_schema": {"type": "string", "enum": list(ACTIONS)}}

    def observe(self):
        return copy.deepcopy({**self.chart, **self.state["observation"],
                              "status": "WIN" if self.success() else "LOSS" if self._failed() else "PLAY"})

    def _failed(self):
        obs = self.state["observation"]
        return self.family == "stars" and (obs["falls"] > 0 or obs["ring"] == "wrong")

    def success(self):
        obs = self.state["observation"]
        if self.family == "meadow":
            return obs["island"] == "meadow"
        if self.family == "stars":
            return obs["bonus"] and not self._failed()
        return obs["progress"] == self.goal

    def step(self, action):
        if self.success() or self._failed() or action not in ACTIONS:
            raise ValueError("Invalid command or episode complete")
        self.proc.stdin.write(json.dumps(action) + "\n")
        self.proc.stdin.flush()
        self.state = json.loads(self.proc.stdout.readline())
        self.steps += 1
        if self.state["lastRing"]:
            self.notes.append({"step": self.steps, **self.state["lastRing"]})
        return Transition(int(self.success()), self.success() or self._failed())

    def metrics(self):
        obs = self.state["observation"]
        return copy.deepcopy({"family": self.family, "notes": self.notes, "ticks": self.state["ticks"],
                              "crossing": self.state["crossing"], "win": int(self.success()),
                              **{k: obs[k] for k in ("position", "island", "progress", "open", "bonus", "falls")}})

    def fingerprint(self):
        return state_hash([self.family, self.steps, self.chart, self.state, self.notes])

    def frame(self):
        return draw(self.observe(), self.family, self.steps, self.limit)

    def close(self):
        self.proc.stdin.close()
        try:
            self.proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            self.proc.wait()
        self.proc.stdout.close()
