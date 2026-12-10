"""Regression checks for the frozen Lite mapping and public observation boundary."""

from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "game_first_exam/benchmarks/stardojo"
sys.path[:0] = [str(ROOT / "game_first_exam/runtime"), str(SOURCE), str(ROOT / "scripts")]
import instance_schema
from set_agent_egress import HOSTS


class StarDojoCatalogTests(unittest.TestCase):
    def test_suite_covers_every_original_lite_entry(self):
        suite = tomllib.loads((ROOT / "configs/game_suites/stardojo-lite.toml").read_text())
        self.assertEqual(suite["tier"], "evaluation")
        actual = set()
        for row in suite["tasks"]:
            task = ROOT / "game_first_exam/tasks/stardojo" / row["name"]
            instance = json.loads((task / "tests/instance.json").read_text())
            self.assertEqual(instance, json.loads((task / "environment/sim/instance.json").read_text()))
            instance_schema.validate(instance)
            self.assertEqual(instance["observation_profile"], instance_schema.OBSERVATION_PROFILE)
            config = tomllib.loads((task / "task.toml").read_text())
            for phase in ("agent", "environment"):
                self.assertEqual(config[phase]["network_mode"], "allowlist")
                self.assertCountEqual(config[phase]["allowed_hosts"], HOSTS)
            self.assertNotIn(instance["env_id"], actual)
            actual.add(instance["env_id"])
        self.assertEqual(actual, set(instance_schema.CATALOG))
        self.assertEqual(len(actual), 100)
        self.assertEqual(Counter(item["difficulty"] for item in instance_schema.CATALOG.values()),
                         {"easy": 56, "medium": 27, "hard": 17})

    def test_original_save_bytes_match_catalog(self):
        for task in instance_schema.CATALOG.values():
            save = next((SOURCE / "vendor/env/tasks/saves" / task["save"]).glob("StarDojo_*"))
            for file, expected in task["save_sha256"].items():
                self.assertEqual(hashlib.sha256((save / file).read_bytes()).hexdigest(), expected)


if __name__ == "__main__":
    unittest.main()
