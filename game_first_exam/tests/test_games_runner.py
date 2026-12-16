"""Scoring and completeness checks for mixed-game runs."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
from run_games import aggregate


def record(benchmark, family, primary, reducer='family_macro'):
    return {'benchmark': benchmark, 'family': family, 'seed': 42, 'digest': 'frozen',
            'metric_spec': {'primary': primary, 'reducer': reducer, 'reducer_version': '1.0.0', 'success_label': 'test'}}


def trial(name, score, success=0, valid=True):
    return {'task': name, 'success': success, 'valid': valid, 'steps': 3,
            'native_metrics': {'score': score, 'achievement_fraction': score,
                               'achievements': {'wood': 1, 'diamond': 0}}}


class Reports(unittest.TestCase):
    def test_native_score_is_preserved_for_valid_binary_failure(self):
        records = {'c1': record('crafter', 'survival', 'achievement_fraction', 'crafter_achievements'),
                   't1': record('textworld', 'cooking', 'score')}
        result = aggregate([trial('c1', .5), trial('t1', .6)], records)
        self.assertTrue(result['complete'])
        self.assertEqual(result['benchmarks']['crafter']['macro_primary_score'], .5)
        self.assertAlmostEqual(result['benchmarks']['crafter']['crafter_score'], 101 ** .5 - 1)
        self.assertEqual(result['benchmarks']['textworld']['macro_primary_score'], .6)
        self.assertNotIn('overall_score', result)

    def test_missing_infrastructure_and_duplicates_cannot_improve_complete_macro(self):
        records = {f't{i}': record('textworld', 'cooking' if i < 2 else 'treasure', 'score') for i in range(3)}
        rows = [trial('t0', 1, 1), trial('t1', 0, valid=False)]
        result = aggregate(rows, records)['benchmarks']['textworld']
        self.assertFalse(result['complete'])
        self.assertIsNone(result['macro_primary_score'])
        self.assertEqual((result['valid'], result['infra_errors'], result['missing']), (1, 1, 1))
        with self.assertRaises(ValueError):
            aggregate([trial('other', 1)], records)
        with self.assertRaises(ValueError):
            aggregate([trial('t0', 1), trial('t0', 0)], records)

    def test_chess_diagnostics_preserve_half_points_and_partial_macro_gate(self):
        outcomes = (
            ("h1", "H", 100, "win", 20),
            ("h2", "H", 50, "draw", 10),
            ("m1", "M", 0, "illegal_action", 1),
            ("m2", "M", 50, "draw", 5),
            ("s1", "S", 0, "unfinished", 0),
            ("s2", "S", 0, "loss", 2),
        )
        outcomes = tuple((f"chess-research-{('french' if index % 2 == 0 else 'italian')}-{family.lower()}-standard",
                          family, points, outcome, plies)
                         for index, (_, family, points, outcome, plies) in enumerate(outcomes))
        records = {name: record("chess-research", family, "match_points")
                   for name, family, *_ in outcomes}

        def score(rows):
            return aggregate(rows, records)["benchmarks"]["chess-research"]

        rows = [
            {**trial(name, points, int(outcome == "win")),
             "native_metrics": {"match_points": points, "outcome": outcome, "agent_legal_plies": plies,
                                "agent_decisions": plies + int(outcome == "illegal_action")}}
            for name, _, points, outcome, plies in outcomes
        ]
        group = score(rows)
        self.assertAlmostEqual(group["macro_primary_score"], 200 / 6)
        self.assertEqual(group["macro_primary_score"], group["mean_primary_score"])
        diagnostics = group["chess_diagnostics"]
        self.assertEqual(diagnostics["outcomes"]["draw"], 2)
        self.assertEqual(diagnostics["outcomes"]["illegal_action"], 1)
        self.assertEqual(diagnostics["at_least_one_legal_white_ply"], 5)
        self.assertEqual(diagnostics["at_least_two_legal_white_plies"], 4)
        self.assertEqual(diagnostics["legal_plies_observed"], 6)
        malformed = {**rows[0], "native_metrics": {**rows[0]["native_metrics"], "agent_legal_plies": 129}}
        recovered = score([malformed, *rows[1:]])
        self.assertEqual(recovered["chess_diagnostics"]["legal_plies_observed"], 5)
        self.assertEqual(recovered["macro_primary_score"], group["macro_primary_score"])
        partial = score([*rows[:3], {**rows[3], "valid": False}])
        self.assertIsNone(partial["macro_primary_score"])
        self.assertIsNotNone(partial["observed_macro_primary_score"])
        self.assertEqual((partial["valid"], partial["infra_errors"], partial["missing"]), (3, 1, 2))
        with self.assertRaisesRegex(ValueError, "multiple attempts"):
            score([*rows, rows[0]])
        one = aggregate(rows[:1], {rows[0]["task"]: records[rows[0]["task"]]})["benchmarks"]["chess-research"]
        self.assertTrue(one["complete"])
        self.assertFalse(one["full_research_suite_planned"])
        self.assertFalse(one["full_research_suite_complete"])
        self.assertTrue(group["full_research_suite_complete"])
        self.assertFalse(partial["full_research_suite_complete"])
        self.assertEqual(one["observed_macro_primary_score"], 100)
        self.assertIsNone(one["macro_primary_score"])
        self.assertIsNone(partial["macro_primary_score"])
        self.assertTrue(partial["full_research_suite_planned"])
        self.assertIsNone(aggregate(
            [{**rows[0], "valid": False}], {rows[0]["task"]: records[rows[0]["task"]]}
        )["benchmarks"]["chess-research"]["macro_primary_score"])
        records[rows[0]["task"]]["metric_spec"]["success_label"] = "different"
        with self.assertRaisesRegex(ValueError, "incompatible metric definitions"):
            score(rows)

    def test_family_macro_weights_families_not_episode_counts(self):
        records = {'a': record('textworld', 'one', 'score'), 'b': record('textworld', 'one', 'score'),
                   'c': record('textworld', 'two', 'score')}
        group = aggregate([trial('a', 1), trial('b', 1), trial('c', 0)], records)['benchmarks']['textworld']
        self.assertAlmostEqual(group['mean_primary_score'], 2 / 3)
        self.assertEqual(group['macro_primary_score'], .5)


if __name__ == '__main__':
    unittest.main()
