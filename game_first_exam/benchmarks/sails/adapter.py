from copy import deepcopy
import json
import os
from pathlib import Path
import subprocess

from contracts import Capabilities, Transition
from encoding import state_hash
from metric_rules import ACTIONS, CONTRACTS, MARKETS, PORTFOLIOS, TARGETS, deadline, ledger, qualifies, record_sale
from runtime_files import validate
from spectator import draw

class Adapter:
    def __init__(self, instance, assets=None):
        self.family = instance["family"]
        self.limit = instance["max_steps"]
        self.level, self.count, self.goal, self.destination, _, _ = TARGETS[self.family]
        self.steps = 0
        self.visited = {0}
        self.history = state_hash([self.family, instance["seed"]])
        self.page = validate(Path(os.environ.get("SAILS_PATH", "/opt/sails")))
        self._start()
        self.opening = self.state["ports"]
        self.deliveries = []
        self.orders = []

    def _start(self):
        self.proc = subprocess.Popen(
            ["node", str(Path(__file__).with_name("market.cjs")), str(self.page), str(self.level), str(self.count)],
            text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        try:
            self.state = json.loads(self.proc.stdout.readline())
        except Exception:
            self.close()
            raise

    def spec(self):
        return {"adapter_version": "1.0.0", "capabilities": Capabilities(False, "enum").to_dict(),
                "action_schema": {"type": "string", "enum": list(ACTIONS)}}

    def success(self):
        return qualifies(self.observe(), self.family)

    def observe(self):
        data = {**self.state, "goal": self.goal, "visited": sorted(self.visited),
                "destination": self.destination}
        if self.family in CONTRACTS:
            data.update(delivery_steps=self.deliveries, due=deadline(self.family, len(self.deliveries)))
        if self.family in PORTFOLIOS:
            data["ledger"] = ledger(self.opening, self.state["ports"], self.state["hold"])
        return deepcopy(data)

    def expired(self):
        due = deadline(self.family, len(self.deliveries))
        return due is not None and self.steps >= due

    def step(self, action):
        if (type(action) is not str or action not in ACTIONS or self.success()
                or self.expired() or self.steps >= self.limit):
            raise ValueError("Invalid order or closed episode")
        previous = self.state
        print(action, file=self.proc.stdin, flush=True)
        self.state = json.loads(self.proc.stdout.readline())
        self.visited.add(self.state["port"])
        self.steps += 1
        self.orders.append(action)
        if self.family in CONTRACTS:
            record_sale(self.family, self.deliveries, self.steps, action, previous, self.state)
        self.history = state_hash([self.history, action])
        return Transition(int(self.success()), self.success() or self.expired())

    def metrics(self):
        result = {"family": self.family, "win": int(self.success()),
                  "port": self.state["port"], "visited": sorted(self.visited),
                  "cash": self.state["cash"], "hold": dict(self.state["hold"])}
        if self.family in MARKETS:
            result.update(opening=self.opening, orders=self.orders)
        if self.family in CONTRACTS:
            result["delivery_steps"] = self.deliveries
        if self.family in PORTFOLIOS:
            result["ledger"] = ledger(self.opening, self.state["ports"], self.state["hold"])
        return deepcopy(result)

    def fingerprint(self):
        return state_hash([self.history, self.steps, self.level, self.state])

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
