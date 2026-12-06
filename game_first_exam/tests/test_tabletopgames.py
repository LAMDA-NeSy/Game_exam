"""Exercise frozen TAG games with Java, the native GUI and the live verifier boundary."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "game_first_exam/runtime"),
                str(ROOT / "game_first_exam/benchmarks/tabletopgames")]
from game_schemas import register_schemas
from grade import grade
from server import InvalidAction
from tag_adapter import Adapter
from tag_metrics import validate_metrics
from tag_server import TagGame

TASKS = ROOT / "game_first_exam/tasks"
GAMES = ("sushi-go", "colt-express", "lawn-and-order")


class TabletopGamesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        register_schemas()

    def test_frozen_reference_episodes(self):
        for game in GAMES:
            for task in sorted((TASKS / game).glob("*-standard")):
                with self.subTest(task=task.name):
                    instance = json.loads((task / "tests/instance.json").read_text())
                    actions = json.loads((task / "solution/actions.json").read_text())
                    adapter = Adapter(instance)
                    try:
                        self.assertEqual(adapter.fingerprint(), instance["initial_state_sha256"])
                        first = adapter.observe()
                        self.assertNotIn("results", first)
                        self.assertEqual(first["seat"], instance["seat"])
                        self.assertEqual(first["players"], instance["players"])
                        if game == "colt-express":
                            self.assertNotIn("scores", first)
                        first["hand"].clear()
                        self.assertTrue(adapter.observe()["hand"])
                        if instance["family"] == "duel":
                            frame = adapter.frame()
                            self.assertEqual((frame.shape[-1], str(frame.dtype)), (3, "uint8"))
                            self.assertGreater(int(frame.max()), int(frame.min()))
                            self.assertEqual(adapter.fingerprint(), instance["initial_state_sha256"])
                        with self.assertRaisesRegex(ValueError, "not available"):
                            adapter.step("9999")
                        for index, action in enumerate(actions):
                            self.assertIn(action, {item["id"] for item in adapter.observe()["legal_actions"]})
                            transition = adapter.step(action)
                            self.assertFalse(transition.truncated)
                            self.assertEqual(transition.terminated, index == len(actions) - 1)
                            self.assertEqual(transition.reward, int(transition.terminated))
                        self.assertTrue(adapter.success())
                        final = adapter.observe()
                        self.assertEqual(final["legal_actions"], [])
                        self.assertEqual(final["results"][instance["seat"]], "WIN_GAME")
                        if instance["family"] == "duel":
                            self.assertEqual(adapter.frame().shape, frame.shape)
                        print(f"{task.name}: native win in {len(actions)} actions, scores {final['scores']}", flush=True)
                    finally:
                        adapter.close()

    def test_rejected_and_incomplete_episodes(self):
        task = TASKS / "sushi-go/sushi-go-duel-i01-standard"
        instance = json.loads((task / "tests/instance.json").read_text())
        with tempfile.TemporaryDirectory() as tmp:
            game = TagGame.open(Adapter, instance, None, tmp)
            try:
                initial = game.observe()
                with self.assertRaises(InvalidAction):
                    game.submit({"action": "9999", "expected_step": 0, "request_id": "invalid"})
                self.assertEqual(game.observe()["observation"], initial["observation"])
                self.assertEqual(game.observe()["step"], 0)
                game.finalize("agent_finished")
                result = grade(game.final, instance, validate_metrics)
                self.assertEqual(result["primary_score"], 0)
                self.assertTrue(result["result_valid"])
                self.assertEqual(game.final["invalid_actions"], 1)
            finally:
                game.close()


if __name__ == "__main__":
    unittest.main()
