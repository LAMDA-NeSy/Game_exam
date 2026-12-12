"""Exercise native Trust histories, policy commitments and incomplete evidence."""
import sys
import unittest
from pathlib import Path

EXAM = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(EXAM / "benchmarks/trust"), str(EXAM / "runtime")]

from adapter import Adapter
from metric_rules import validate_metrics


def evidence(game):
    return {"steps": game.tick, "metrics": game.metrics(), "success": game.success(),
            "return": int(game.success()), "terminated": game.status != "PLAY", "truncated": False}


class TrustTests(unittest.TestCase):
    def start(self, family):
        game = Adapter({"family": family, "seed": 42})
        self.addCleanup(game.close)
        return game

    def test_native_copycat(self):
        game = self.start("accord")
        game.step("cheat")
        game.step("cooperate")
        game.step("cooperate")
        self.assertEqual(game.metrics()["matches"][0],
                         {"history": ["DC", "CD", "CC"], "score": 4, "rival_score": 4, "mutual": 1})
        self.assertFalse(game.success())
        validate_metrics(evidence(game), {"family": "accord"})

    def test_recovery_is_mandatory_even_above_score_target(self):
        game = self.start("repair")
        for move in "CCDCCDCCCCCC":
            game.step("cooperate" if move == "C" else "cheat")
        match = game.metrics()["matches"][0]
        self.assertEqual(match["score"], 23)
        self.assertEqual(match["mutual"], 9)
        self.assertEqual(match["history"][6], "CC")
        self.assertEqual(game.status, "LOSS")
        validate_metrics(evidence(game), {"family": "repair"})

    def test_synchronized_policy_and_deterministic_errors(self):
        game = self.start("noise")
        twin = self.start("noise")
        while game.status == "PLAY":
            self.assertEqual(game.fingerprint(), twin.fingerprint())
            obs = game.observe()
            obs["matches"][0]["history"].append("DD")
            obs["matches"][0]["flip_you"].append(1)
            obs["policy"]["start"] = "D"
            self.assertEqual(game.fingerprint(), twin.fingerprint())
            key = game.next_key()
            self.assertNotIn(key, game.policy)
            game.step("cooperate")
            twin.step("cooperate")
            self.assertEqual(game.policy[key], "C")
            validate_metrics(evidence(game), {"family": "noise"})
        self.assertEqual(game.fingerprint(), twin.fingerprint())
        self.assertEqual(game.matches[0]["history"][3:5], ["DC", "CD"])
        self.assertEqual(game.status, "LOSS")

    def test_reject_payoff_or_policy_changes(self):
        game = self.start("summit")
        game.step("cooperate")
        game.step("cheat")
        snapshot = evidence(game)
        validate_metrics(snapshot, {"family": "summit"})
        snapshot["metrics"]["policy"]["start"] = "D"
        with self.assertRaises(ValueError):
            validate_metrics(snapshot, {"family": "summit"})
        snapshot = evidence(game)
        snapshot["metrics"]["matches"][0]["score"] += 1
        with self.assertRaises(ValueError):
            validate_metrics(snapshot, {"family": "summit"})


if __name__ == "__main__":
    unittest.main()
