"""Exercise the native engine, public HTTP protocol, recording and isolated grade."""

import json
import sys
import tempfile
import unittest
from http.server import HTTPServer
from pathlib import Path
from threading import Thread
import runpy
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
EXAM = ROOT / "game_first_exam"
TASKS = EXAM / "tasks/crowds"
sys.path[:0] = [str(EXAM / "benchmarks/crowds"), str(EXAM / "runtime"), str(ROOT / "shared/connection")]

import instance_schema
from adapter import Adapter
from config_schema import register_instance_schema, validate_instance
from game_client import GameClient
from grade import grade
from metric_rules import outcomes, validate_metrics
from server import Game, Handler

register_instance_schema(instance_schema)
CONTROL = TASKS / "crowds-bridge-i01-standard"


def load(task):
    return json.loads((task / "tests/instance.json").read_text())


def play(task, script, output):
    config = load(task)
    game = Game.open(Adapter, config, None, output)
    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        server.game = game
        worker = Thread(target=server.serve_forever, args=(0.02,))
        worker.start()
        try:
            client = GameClient(f"http://127.0.0.1:{server.server_port}", startup_timeout=3)
            with patch("game_client.GameClient", return_value=client):
                runpy.run_path(str(script), run_name="__main__")
        finally:
            server.shutdown()
            worker.join()
            game.close()
    return json.loads((output / "final.json").read_text())


class NativeTests(unittest.TestCase):
    def test_opening(self):
        config = load(CONTROL)
        game = Adapter(config)
        self.addCleanup(game.close)
        game.spec()
        game.observe()
        self.assertEqual(game.frame().shape[2], 3)
        self.assertEqual(game.fingerprint(), config["initial_state_sha256"])
        config["seed"] += 1
        with self.assertRaises(ValueError):
            validate_instance(config)

    def test_budget_toggle_and_no_submission(self):
        config = load(CONTROL)
        game = Adapter(config)
        self.addCleanup(game.close)
        game.step("pick 0")
        game.step("pick 1")
        self.assertEqual(game.observe()["chosen"], [0])
        game.step("pick 0")
        self.assertEqual(game.observe()["chosen"], [])
        self.assertEqual(game.step("pick 5").reward, 0)
        final = {"metrics": game.metrics(), "return": 0, "success": False,
                 "steps": 4, "terminated": False, "truncated": False}
        validate_metrics(final, config)
        final["metrics"]["coverage"] = 1
        with self.assertRaises(ValueError):
            validate_metrics(final, config)

    def test_signed_delegates_and_grouped_motions(self):
        layout = {"mode": "panel", "options": list(range(5)),
                  "meetings": [[[1, 2, 3, 4, 5], [1, 2, -3, 4, 5]]]}
        self.assertEqual(outcomes(layout, [0, 1]), [{"votes": [2, 3], "passed": True}])
        self.assertEqual(outcomes(layout, [0]), [{"votes": [1, 2], "passed": False}])
        self.assertEqual(outcomes(layout, [0, 1, 3]), [{"votes": [3, 4], "passed": False}])

    def test_partial_score_and_tampered_results(self):
        task = TASKS / "crowds-dissent-i01-standard"
        config = load(task)
        game = Adapter(config)
        self.addCleanup(game.close)
        # One missing delegate should lose two complete meetings.
        actions = json.loads((task / "solution/route.json").read_text())
        for action in actions[:-2]:
            game.step(action)
        transition = game.step("run")
        self.assertEqual(transition.reward, 3 / 5)
        self.assertTrue(transition.terminated)
        final = {"metrics": game.metrics(), "return": 3 / 5, "success": False,
                 "steps": len(actions) - 1, "terminated": True, "truncated": False}
        validate_metrics(final, config)
        final["metrics"]["results"][0]["votes"][0] += 1
        with self.assertRaises(ValueError):
            validate_metrics(final, config)

    def test_constrained_cases(self):
        for family in instance_schema.FAMILIES:
            if family in ("bridge", "firebreak"):
                continue
            with self.subTest(family=family):
                layout = instance_schema.load_layout(family)
                self.assertFalse(any(row["passed"] for row in outcomes(layout, [])))
                if layout["mode"] == "seed":
                    for case in layout["cases"]:
                        audience = set(case["required"] + case["protected"])
                        self.assertTrue(audience.isdisjoint(layout["options"]))

    def test_progression(self):
        for names in (("spark", "threshold", "tipping"),
                      ("coalition", "balance", "consensus"),
                      ("forum", "dissent", "pluralism")):
            with self.subTest(theme=names):
                rows = [instance_schema.load_layout(name) for name in names]
                for left, right in zip(rows, rows[1:]):
                    self.assertLess(left["budget"], right["budget"])
                    self.assertLess(len(left["options"]), len(right["options"]))
                    if left["mode"] == "panel":
                        self.assertLess(len(left["meetings"]), len(right["meetings"]))
                        self.assertLess(max(map(len, left["meetings"])),
                                        min(map(len, right["meetings"])))
                    else:
                        self.assertLess(len(left["cases"]), len(right["cases"]))

    def test_native_interventions(self):
        # Check both interpreters on plans other than the reference solutions.
        for family in instance_schema.FAMILIES:
            with self.subTest(family=family):
                config = load(TASKS / f"crowds-{family}-i01-standard")
                game = Adapter(config)
                try:
                    game.step("pick 0")
                    result = game.step("run")
                    validate_metrics({"steps": 2, "metrics": game.metrics(), "return": result.reward,
                                      "success": game.success(), "terminated": True, "truncated": False}, config)
                finally:
                    game.close()

    def test_oracles_and_control(self):
        cases = [(task, task / "solution/solve.py", 1) for task in sorted(TASKS.glob("*-standard"))]
        self.assertEqual(len(cases), 15)
        cases.append((CONTROL, EXAM / "tests/benchmarks/crowds/loss.py", 0))
        for task, script, expected in cases:
            with self.subTest(task=task.name, score=expected), tempfile.TemporaryDirectory() as directory:
                output = Path(directory)
                final = play(task, script, output)
                self.assertIn(final["reason"], ("native_terminated", "step_limit"), final.get("error"))
                result = grade(final, load(task), validate_metrics)
                self.assertEqual(result["primary_score"], expected)
                self.assertTrue(result["result_valid"])
                self.assertGreater((output / "replay.mp4").stat().st_size, 0)
                self.assertFalse(json.loads((output / "recording.json").read_text())["render_error"])
                final["metrics"]["win"] = 1 - expected
                with self.assertRaises(ValueError):
                    grade(final, load(task), validate_metrics)


if __name__ == "__main__":
    unittest.main()
