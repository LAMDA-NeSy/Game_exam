from collections import Counter
from io import BytesIO
import json
import queue
from pathlib import Path
import tempfile
import tomllib
import unittest

import isolated
import schedule
import series
from task.environment import baseline_protocol


class BotRepliesTests(unittest.TestCase):
    def test_wall_guard_uses_arrival_time_for_both_seats(self):
        replies = isolated.BotReplies()
        replies.put((9.95, 10.0, b"1 S S S"))
        replies.put((10.05, 10.1, b"1 S S S"))
        replies.deadline = 10.0
        self.assertEqual(replies.get_nowait(), (10.0, b"1 S S S"))
        with self.assertRaises(queue.Empty):
            replies.get_nowait()
        replies.put((10.1, 10.1, None))
        self.assertEqual(replies.get_nowait(), (10.1, None))


class BaselineProtocolTests(unittest.TestCase):
    def test_only_practice_seed_style_and_seat_are_accepted(self):
        request = {"seed": 8, "style": "auto", "seat": 1}
        wire = BytesIO()
        baseline_protocol.send(wire, request)
        wire.seek(0)
        self.assertEqual(baseline_protocol.start_fields(baseline_protocol.read(wire, 128)),
                         (8, "auto", 1))
        for invalid in ({**request, "seed": 1 << 32}, {**request, "seat": True},
                        {**request, "style": "unknown"}, {**request, "metadata": "extra"}):
            with self.subTest(request=invalid), self.assertRaises(ValueError):
                baseline_protocol.start_fields(invalid)

    def test_frame_size_and_shape(self):
        for raw in (b'[]\n', b'{"seed":1}', b'{"seed":123456789}\n'):
            with self.subTest(frame=raw), self.assertRaises(ValueError):
                baseline_protocol.read(BytesIO(raw), 12)


class StagedTaskTests(unittest.TestCase):
    def test_real_development_keeps_the_baseline_out_of_the_task_context(self):
        with tempfile.TemporaryDirectory() as tmp:
            task = series.stage_task(Path(tmp), "tank:dev-pin", ["model.example"])
            self.assertEqual({p.relative_to(task).as_posix() for p in task.rglob("*") if p.is_file()},
                             {"instruction.md", "task.toml", "environment/docker-compose.yaml",
                              "environment/Dockerfile", "solution/solve.sh"})
            config = tomllib.loads((task / "task.toml").read_text())
            self.assertEqual(config["agent"]["allowed_hosts"], ["model.example"])
            self.assertEqual((task / "environment/Dockerfile").read_text(), "FROM tank:dev-pin\n")
            compose = (task / "environment/docker-compose.yaml").read_text()
            self.assertIn("image: gameexam-meowtank:baseline", compose)
            self.assertIn("TANK_BASELINE_HOST: 127.0.0.1", compose)

    def test_offline_development_uses_internal_practice_network(self):
        with tempfile.TemporaryDirectory() as tmp:
            task = series.stage_task(Path(tmp), "tank:dev-pin", [], offline=True)
            self.assertTrue((task / "solution/solve.sh").is_file())
            compose = (task / "environment/docker-compose.yaml").read_text()
            self.assertIn("TANK_BASELINE_HOST: baseline", compose)
            self.assertIn("internal: true", compose)


class ScheduleTests(unittest.TestCase):
    def test_private_commitment_and_paired_seats(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp) / "fixture"
            proof = schedule.prepare(run)
            sealed = schedule.load(run)
            self.assertEqual(schedule.commitment(sealed), proof)
            games = list(schedule.games(sealed))
            self.assertEqual(len(games), 30)
            self.assertEqual(Counter(x["a_seat"] for x in games), {0: 15, 1: 15})
            self.assertEqual(Counter(x["style"] for x in games),
                             {"open": 8, "brick": 8, "water": 8, "steel": 6})
            self.assertEqual(len({game["seed"] for game in games}), 15)
            for first, second in zip(games[::2], games[1::2]):
                self.assertEqual((first["seed"], first["style"]), (second["seed"], second["style"]))
                self.assertNotEqual(first["a_seat"], second["a_seat"])
                self.assertGreaterEqual(first["seed"], schedule.OFFICIAL_START)
            self.assertEqual(run.stat().st_mode & 0o777, 0o700)

    def test_reject_practice_seed_and_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            run = Path(tmp) / "fixture"
            schedule.prepare(run)
            sealed = schedule.load(run)
            row = sealed["maps"][0]
            row["first_a_seat"] ^= 1
            (run / "private-schedule.json").write_text(json.dumps(sealed))
            with self.assertRaisesRegex(ValueError, "commitment"):
                schedule.load(run)
            for seed in (8, 100, 200, schedule.PRACTICE_STOP - 1, schedule.OFFICIAL_STOP):
                row["seed"] = seed
                with self.assertRaisesRegex(ValueError, "reserved namespace"):
                    schedule.validate(sealed)

    def test_points_and_incomplete_series_are_distinct(self):
        rows = [{"points_a": 1, "points_b": 0}] * 16 + [{"points_a": 0, "points_b": 1}] * 10
        rows += [{"points_a": 0.5, "points_b": 0.5}] * 4
        self.assertEqual(series.summary(rows)["scores"]["A"],
                         {"wins": 16, "draws": 4, "losses": 10, "points": 18.0})
        self.assertEqual(series.summary(rows)["winner"], "A")
        self.assertIsNone(series.summary(rows[:-1])["winner"])


if __name__ == "__main__":
    unittest.main()
