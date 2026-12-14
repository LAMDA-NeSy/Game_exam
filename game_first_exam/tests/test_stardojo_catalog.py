"""Regression checks for the frozen Lite mapping and public observation boundary."""

import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "game_first_exam/benchmarks/stardojo"
sys.path[:0] = [str(ROOT / "game_first_exam/runtime"), str(SOURCE), str(ROOT / "scripts")]
import files_image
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

    def test_manual_and_agent_boundary(self):
        manual = SOURCE / "game_manual.md"
        text = manual.read_text().casefold()
        public = {
            "/app/game_client.py": ROOT / "game_first_exam/runtime/game_client.py",
            "/app/service_connection.py": ROOT / "shared/connection/service_connection.py",
            "/app/game_manual.md": manual,
        }
        tasks = list((ROOT / "game_first_exam/tasks/stardojo").glob("*/instruction.md"))
        self.assertEqual(len(tasks), 100)
        for path in tasks:
            with self.subTest(task=path.parent.name):
                dockerfile = path.parent / "environment/Dockerfile"
                self.assertEqual(files_image.copied_from(dockerfile), (public, []))
                copies = re.findall(r"(?im)^\s*(?:COPY|ADD)\s+.*$", dockerfile.read_text())
                self.assertEqual(len(copies), len(public))
                self.assertIn("chmod 0444 /app/game_manual.md", dockerfile.read_text())
                body = path.read_text()
                query = re.search(r"grep -in '([a-z ]+)' /app/game_manual\.md", body)
                self.assertIsNotNone(query)
                self.assertIn(query[1], text)
                config = tomllib.loads((path.parent / "task.toml").read_text())
                self.assertIn(config["task"]["description"], body)
                example = body.split("```python\n")[1].split("```")[0]
                self.assertFalse(any(isinstance(node, ast.Attribute) and node.attr == "step"
                                     for node in ast.walk(ast.parse(example))))

    def test_mod_profile_and_legacy_binding(self):
        manifest = json.loads((SOURCE / "vendor/StardojoMod/manifest.json").read_text())
        self.assertEqual(manifest["Version"], instance_schema.VERSIONS["stardojomod"])
        path = next((ROOT / "game_first_exam/tasks/stardojo").glob("*/tests/instance.json"))
        case = json.loads(path.read_text())
        case["observation_profile"] = "local-rgb-v2"
        with self.assertRaises(ValueError):
            instance_schema.validate(case)
        case["engine_versions"] = instance_schema.LEGACY_VERSIONS
        entry = instance_schema.CATALOG[case["env_id"]]
        case["initial_state_sha256"] = instance_schema.initial_binding(entry, case["engine_versions"])
        instance_schema.validate(case)
        case["observation_profile"] = instance_schema.OBSERVATION_PROFILE
        with self.assertRaises(ValueError):
            instance_schema.validate(case)

    def test_original_save_bytes_match_catalog(self):
        for task in instance_schema.CATALOG.values():
            save = next((SOURCE / "vendor/env/tasks/saves" / task["save"]).glob("StarDojo_*"))
            for file, expected in task["save_sha256"].items():
                self.assertEqual(hashlib.sha256((save / file).read_bytes()).hexdigest(), expected)


if __name__ == "__main__":
    unittest.main()
