"""One plan, submitted once to all native simulations in a scenario."""
import json

from instance_schema import load_layout
from native_game import HERE, NativeGame


class Adapter(NativeGame):
    def __init__(self, instance, assets=None):
        self.family = instance["family"]
        self.layout = load_layout(self.family)
        self.picks = set()
        self.total = len(self.layout.get("cases") or self.layout["meetings"])
        self.actions = ["run"] + [f"pick {i}" for i in range(len(self.layout["options"]))]
        self.start(["node", str(HERE / "engine.cjs"), self.family])

    def coverage(self):
        return sum(result["passed"] for result in self.board["results"]) / self.total

    def evidence(self):
        return {**self.board, "chosen": sorted(self.picks), "coverage": self.coverage()}

    def observe(self):
        return {**self.layout, **super().observe(), "chosen": sorted(self.picks),
                "coverage": self.coverage()}

    def play(self, action):
        if action == "run":
            self.send(json.dumps(sorted(self.picks)))
            self.status = "WIN" if self.coverage() == 1 else "LOSS"
            return
        index = int(action.split()[1])
        if index in self.picks:
            self.picks.remove(index)
        elif len(self.picks) < self.layout["budget"]:
            self.picks.add(index)
