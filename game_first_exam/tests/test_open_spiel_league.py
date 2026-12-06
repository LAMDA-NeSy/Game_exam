"""Check the tournament's native cases, public views and forfeit handling."""
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "game_first_exam/benchmarks/open_spiel"))
from league import official_cases
from league_game import ControllerFailure, play, start
from league_practice import EXAMPLES, examples


class OpenSpielLeagueTests(unittest.TestCase):
    def test_practice_and_frozen_match_cases(self):
        for track in EXAMPLES:
            with self.subTest(track=track):
                practice = list(examples(track))
                cases = official_cases(track, 93)
                self.assertEqual(cases, official_cases(track, 93))
                self.assertEqual(len(practice), 3)
                self.assertEqual(len(cases), 3)
                for case in practice + cases:
                    game, _, _ = start(case)

                    def choose(seat, view):
                        reconstructed = game.new_initial_state()
                        for action in view["history"]:
                            reconstructed.apply_action(action)
                        self.assertEqual(reconstructed.current_player(), seat)
                        self.assertEqual(reconstructed.observation_string(seat), view["board"])
                        self.assertEqual([str(a) for a in reconstructed.legal_actions()],
                                         [a["id"] for a in view["legal_actions"]])
                        self.assertNotIn("seed", view)
                        return view["legal_actions"][0]["id"]

                    first = play(case, choose)
                    self.assertEqual(first["outcome"], "native")
                    self.assertEqual(first, play(case, choose))
                for case in cases:
                    self.assertNotIn(case["seed"], {example["seed"] for example in practice})
                    if track != "backgammon":
                        self.assertNotIn(case["opening"], [example["opening"] for example in practice])

    def test_invalid_move_and_timeout_are_seat_forfeits(self):
        case = next(examples("oware"))
        seat = start(case)[1].current_player()
        self.assertEqual(play(case, lambda *_: "illegal"),
                         {"outcome": "forfeit", "seat": seat, "reason": "illegal_action"})

        def timeout(*_):
            raise ControllerFailure("decision_timeout")

        self.assertEqual(play(case, timeout),
                         {"outcome": "forfeit", "seat": seat, "reason": "decision_timeout"})


if __name__ == "__main__":
    unittest.main()
