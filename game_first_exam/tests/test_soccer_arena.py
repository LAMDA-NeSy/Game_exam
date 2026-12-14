"""Check source collection and formal score evidence without running paid models."""
import io
import tempfile
import sys
import tarfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "game_first_exam/benchmarks/soccer-arena"))
from submission import MAX_BYTES, parse_archive
from metric_rules import validate_leg

sys.path.insert(0, str(ROOT / "scripts"))
from run_soccer import play_series


def archive(source, member_type=tarfile.REGTYPE, name="brain.js"):
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w") as out:
        info = tarfile.TarInfo(name)
        info.type = member_type
        if info.isfile():
            info.size = len(source)
            out.addfile(info, io.BytesIO(source))
        else:
            out.addfile(info)
    return stream.getvalue()


class SourceEvidence(unittest.TestCase):
    def test_seals_exact_utf8_and_rejects_non_regular_or_oversized_input(self):
        code = b"function decide(view) { return {}; }\n"
        self.assertEqual(parse_archive(archive(code)), code)
        for raw in (archive(b""), archive(b"x" * (MAX_BYTES + 1)), archive(b"\xff"),
                    archive(b"", tarfile.SYMTYPE), archive(code, name="../brain.js")):
            with self.subTest(size=len(raw)), self.assertRaises(ValueError):
                parse_archive(raw)

    def test_formal_away_score_is_from_submission_seat(self):
        hashes = ["a" * 64, "b" * 64]
        leg = {"schema": "soccer-arena-leg/1.0", "mode": "official", "seed": 7003, "side": "away",
               "half_length_s": 300, "reason": "fulltime", "score": [1, 0], "xg": [0.75, 0.25],
               "shots": [7, 3], "xgd": -0.5, "ticks": 36669, "sim_seconds": 611.15,
               "elapsed_s": 611.16, "source_sha256": hashes, "versions": [1, 1], "policy_failures": {}}
        validate_leg(leg, 7003, "away", hashes)
        validate_leg({**leg, "repeat": 2}, 7003, "away", hashes, repeat=2)
        with self.assertRaises(ValueError):
            validate_leg({**leg, "repeat": 1}, 7003, "away", hashes, repeat=2)
        for changes in ({"elapsed_s": 14}, {"xgd": 0.5}, {"source_sha256": hashes[::-1]},
                        {"versions": [1, 2]}, {"reason": "wall_timeout"}):
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                validate_leg({**leg, **changes}, 7003, "away", hashes)


    def test_live_leg_cannot_credit_an_opponent_policy_change(self):
        hashes = ["a" * 64, "b" * 64]
        leg = {"schema": "soccer-arena-leg/1.0", "mode": "live", "seed": 7003,
               "side": "away", "repeat": 1, "half_length_s": 300, "reason": "fulltime",
               "score": [1, 2], "xg": [0.25, 0.75], "shots": [3, 7], "xgd": 0.5,
               "ticks": 36669, "sim_seconds": 611.15, "elapsed_s": 611.16,
               "source_sha256": hashes, "policy_failures": {}, "versions": [1, 2],
               "version_history": [[{"source_sha256": hashes[0]}],
                                   [{"source_sha256": hashes[1]}, {"source_sha256": "c" * 64}]]}
        validate_leg(leg, 7003, "away", hashes, repeat=1, live=True)
        with self.assertRaises(ValueError):
            validate_leg({**leg, "versions": [2, 2]}, 7003, "away", hashes, repeat=1, live=True)


class SeriesSchedule(unittest.TestCase):
    def test_four_legs_per_seed_with_home_away_mapping_and_complete_groups(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            (out / "A.js").write_text("A")
            (out / "B.js").write_text("B")
            def play_leg(node, directory, seed, side, repeat, hashes, image, env):
                status = "policy_failure" if (seed, side, repeat) == (7004, "away", 2) else "fulltime"
                return {"status": status, "seed": seed, "side": side, "repeat": repeat,
                        "a_xgd": repeat * (1 if side == "home" else -0.5) if status == "fulltime" else None}
            seeds = range(7003, 7010)
            with patch("run_soccer.play_leg", side_effect=play_leg) as play:
                rows, completed = play_series("node", out, seeds, 2, "image")
            self.assertEqual(len(rows), 28)
            self.assertEqual({(row["seed"], row["side"], row["repeat"]) for row in rows},
                             {(seed, side, repeat) for seed in seeds for side in ("home", "away")
                              for repeat in (1, 2)})
            self.assertEqual(completed, [{"seed": seed, "a_xgd": 0.375} for seed in seeds if seed != 7004])
            calls = play.call_args_list
            self.assertEqual(calls[0].args[5], calls[1].args[5][::-1])
            self.assertEqual(calls[0].args[5], calls[2].args[5])
            self.assertEqual(calls[1].args[5], calls[3].args[5])


if __name__ == "__main__":
    unittest.main()
