"""Exercise the native engine, public HTTP protocol, recording and isolated grade."""

import json
import subprocess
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
TASKS = EXAM / "tasks/skatepark"
sys.path[:0] = [str(EXAM / "benchmarks/skatepark"), str(EXAM / "runtime"), str(ROOT / "shared/connection")]

import instance_schema
from adapter import Adapter
from config_schema import register_instance_schema, validate_instance
from game_client import GameClient
from grade import grade
from metric_rules import validate_metrics
from server import Game, Handler

register_instance_schema(instance_schema)
CONTROL = TASKS / "skatepark-kickoff-i01-standard"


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

    def test_pro_controls_and_banking(self):
        config = load(CONTROL)
        game = Adapter(config)
        self.addCleanup(game.close)
        self.assertEqual(game.state["controls"], "pro")
        self.assertEqual(game.state["position"], [9, 0, 3])
        start = game.fingerprint()
        game.observe()["target"]["tricks"].clear()
        self.assertEqual(game.observe()["target"]["tricks"], ["Kickflip"])
        for action in ("auto", "reset", "flipflip", "pushleft"):
            with self.assertRaises(ValueError):
                game.step(action)
        self.assertEqual(start, game.fingerprint())
        for _ in range(8):
            self.assertFalse(game.step("coast").terminated)
        self.assertEqual(game.state["speed"], 0)
        for action in ["push"] * 12 + ["flip"] * 5:
            self.assertFalse(game.step(action).terminated)
        self.assertEqual(game.state["pending"], 250)
        self.assertEqual(game.state["banked"], 0)
        for _ in range(8):
            if game.step("coast").terminated:
                break
        self.assertEqual(game.observe()["status"], "WIN")
        self.assertEqual(game.state["last"], [["Kickflip", 250, None, 0]])
        with self.assertRaises(ValueError):
            game.step("coast")

    def test_bail_stops_inside_action(self):
        config = load(CONTROL)
        game = Adapter(config)
        self.addCleanup(game.close)
        for action in ["push"] * 15 + ["flip", "left", "left", "coast", "coast"]:
            if game.step(action).terminated:
                break
        self.assertEqual(game.observe()["status"], "LOSS")
        self.assertIn("bail", game.state["events"])
        self.assertLess(game.state["ticks"], 18 * game.steps)
        self.assertEqual(game.state["pending"], 0)
        with self.assertRaises(ValueError):
            game.step("push")

    def test_grind_evidence_and_clock(self):
        task = TASKS / "skatepark-coastline-i01-standard"
        config = load(task)
        game = Adapter(config)
        self.addCleanup(game.close)
        for action in json.loads((task / "solution/route.json").read_text()):
            game.step(action)
        metrics = game.metrics()
        self.assertEqual(metrics["banked"], 26847)
        self.assertEqual([row[2] for row in metrics["last"] if row[2]],
                         ["flat rail", "long ledge", "nw curb"])
        final = {"metrics": metrics, "steps": game.steps, "terminated": True,
                 "success": True, "return": 1, "truncated": False}
        validate_metrics(final, config)
        for field, value in [("ticks", 10), ("mode", "air"), ("banked", 99999),
                             ("speed", 0), ("controls", "auto"), ("best", 0),
                             ("last", metrics["last"][::-1])]:
            with patch.dict(metrics, {field: value}), self.assertRaises(ValueError):
                validate_metrics(final, config)
        metrics["last"][0][3] = 1
        with self.assertRaises(ValueError):
            validate_metrics(final, config)
        self.assertGreaterEqual(game.metrics()["last"][0][3], 120)

    def test_expired_session_cannot_win(self):
        task = sorted(TASKS.glob("*-standard"))[-1]
        with tempfile.TemporaryDirectory() as directory:
            config = load(task)
            game = Game.open(Adapter, config, None, Path(directory), wall_clock=1)
            try:
                game.observe()
                game.started -= 2
                self.assertTrue(game.observe()["done"])
                self.assertEqual(game.final["reason"], "time_limit")
                verdict = grade(game.final, config, validate_metrics)
                self.assertTrue(verdict["result_valid"])
                self.assertEqual(verdict["primary_score"], 0)
            finally:
                game.close()

    def test_oracles_and_control(self):
        cases = [(task, task / "solution/solve.py", 1) for task in sorted(TASKS.glob("*-standard"))]
        self.assertEqual(len(cases), 5)
        cases.append((CONTROL, EXAM / "tests/benchmarks/skatepark/loss.py", 0))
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
