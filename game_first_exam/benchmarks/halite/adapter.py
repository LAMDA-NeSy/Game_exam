"""Play 20 independent Kaggle Halite matches through a single coding-agent client."""
import json
import random

from kaggle_environments.core import Environment
from kaggle_environments.envs.halite import halite as native

from contracts import Capabilities, Transition
from encoding import state_hash
from instance_schema import OPENING, PRIMARY, TARGETS, TURNS
from metric_rules import credit
from spectator import render


class Adapter:
    def __init__(self, instance, assets=None):
        self.base_seed = instance["seed"]
        self.matches = []
        self._start()

    def _start(self):
        self.index = len(self.matches)
        self.count = 2 if self.index < 10 else 4
        self.seed = self.base_seed + self.index
        random.seed(self.seed)
        config = {"episodeSteps": TURNS + 1, "randomSeed": self.seed}
        self.env = Environment(specification=native.specification, configuration=config,
                               interpreter=native.interpreter, renderer=native.renderer,
                               html_renderer=native.html_renderer)
        self.env.reset(self.count)
        if self.env.state[0].observation["players"][0][0] != OPENING:
            raise ValueError("Unexpected starting bank")

    def spec(self):
        return {"adapter_version": "1.0.0", "capabilities": Capabilities(False, "text").to_dict(),
                "action_schema": {"type": "string", "max_length": 4096, "pattern": r"(?s)\s*\{.*\}\s*"},
                "fields": native.specification["observation"], "matches": len(TARGETS), "turns": TURNS}

    def observe(self):
        return dict(self.env.state[0].observation, match=self.index + 1, target=TARGETS[self.index],
                    completed=len(self.matches), last_result=self.matches[-1] if self.matches else None)

    def step(self, action):
        orders = [parse(action)]
        obs = self.env.state[0].observation
        for i in range(1, self.count):
            active = self.env.state[i].status == "ACTIVE"
            orders.append(native.random_agent(dict(obs, player=i), self.env.configuration) if active else {})
        self.env.step(orders)
        status = [s.status for s in self.env.state]
        if any(s not in ("ACTIVE", "DONE") for s in status):
            raise ValueError("Invalid native player status")
        reward = 0.0
        if self.env.done or status[0] == "DONE":
            obs = self.env.state[0].observation
            banks = [p[0] for p in obs["players"]]
            target = TARGETS[self.index]
            value = credit(banks[0], target)
            self.matches.append({"seed": self.seed, "target": target, "tick": obs["step"],
                                 "banks": banks, "status": status, "net": banks[0] - OPENING,
                                 "score": value})
            reward = value / len(TARGETS)
            if not self.finished():
                self._start()
        return Transition(reward, terminated=self.finished())

    def finished(self):
        return len(self.matches) == len(TARGETS)

    def score(self):
        return sum(m["score"] for m in self.matches) / len(TARGETS)

    def success(self):
        return self.score() == 1.0

    def metrics(self):
        return {"win": int(self.success()), PRIMARY: self.score(), "matches": list(self.matches),
                "current_tick": 0 if self.finished() else self.env.state[0].observation["step"]}

    def fingerprint(self):
        return state_hash([self.observe(), self.metrics(), random.getstate()])

    def frame(self):
        return render(self.observe(), self.score())

    def close(self):
        pass


def parse(action):
    try:
        orders = json.loads(action)
    except (ValueError, RecursionError):
        return {}
    allowed = {"SPAWN", "CONVERT", "NORTH", "SOUTH", "EAST", "WEST"}
    return {key: move for key, move in orders.items() if isinstance(move, str) and move in allowed}
