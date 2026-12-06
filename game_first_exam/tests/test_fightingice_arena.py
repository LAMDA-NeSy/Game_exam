"""FightingICE Arena training, evidence, and player-protocol tests."""
import asyncio
from base64 import b64encode
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import socket
from struct import pack, pack_into
import sys
import tempfile
import tomllib
import unittest

BENCHMARK = Path(__file__).resolve().parents[1] / "benchmarks/fightingice"
sys.path.insert(0, str(BENCHMARK))
import arena
from adapter import relay
from arena_client import bundle, request
from arena_runtime import load_model_profile, snapshot, stage_author
from arena_training import Training
from competition_results import ARENA_PROFILE, match_round_count, verify_evidence
from competition_wire import packet, public_state, receive, send
from replay import check_recording, match_rounds


class ArenaTests(unittest.TestCase):
    def test_authoring_task(self):
        with tempfile.TemporaryDirectory() as tmp:
            task = Path(tmp) / "task"
            standard = (BENCHMARK / "arena_task/instruction.md").read_text()
            for seconds in (1800, 120):
                with self.subTest(seconds=seconds):
                    target = task / str(seconds)
                    stage_author(target, timeout=seconds, codex_version="0.167.1")
                    self.assertEqual((target / "instruction.md").read_text(), standard.replace(
                        "**1800 second**", f"**{seconds} second**", 1))
                    config = tomllib.loads((target / "task.toml").read_text())
                    self.assertEqual(config["agent"], {
                        "timeout_sec": seconds, "network_mode": "allowlist", "allowed_hosts": [],
                    })
                    self.assertEqual(config["artifacts"], ["/app/output/"])
                    self.assertEqual(config["verifier"]["network_mode"], "no-network")
                    self.assertIn("@openai/codex@0.167.1", (target / "environment/Dockerfile").read_text())
                    job = json.loads((target / "author-job.json").read_text())
                    self.assertEqual((job["n_attempts"], job["retry"]["max_retries"]), (1, 0))

    def test_single_native_agent_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "profile.json"
            agent = {"name": "codex", "model_name": "deepseek-flash", "extra_allowed_hosts": ["api.deepseek.com"]}
            profile = {"agents": [agent]}
            path.write_text(json.dumps(profile))
            self.assertEqual(load_model_profile(path), profile)
            for invalid in (
                {**profile, "tasks": [{}]}, {**profile, "n_attempts": 2},
                {"agents": [agent, agent]},
                {"agents": [{**agent, "override_timeout_sec": 900}]},
                {"agents": [{**agent, "extra_allowed_hosts": ["*.deepseek.com"]}]},
            ):
                path.write_text(json.dumps(invalid))
                with self.assertRaises(ValueError):
                    load_model_profile(path)

    def test_practice_and_explicit_snapshot_selection(self):
        def play(destination, setups, match, *, timeout):
            self.assertIn("student", setups)
            self.assertEqual(match_round_count(match), 1)
            self.assertGreater(timeout, 0)
            return {"points": [[1, 111, 222, 300]]}

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "candidate"
            source.mkdir()
            (source / "controller.py").write_text("revision = 1\n")
            training = Training(root, 1800, play, {})
            endpoint = root / "coach.sock"
            practice = {"command": "spar", "level": 3}
            with training.listen(endpoint):
                self.assertIn("error", request({"command": "time"}, endpoint))
                asyncio.run(training.start(None))
                self.assertGreater(request({"command": "time"}, endpoint)["remaining_seconds"], 1790)
                first = request({**practice, "side": "p1", "files": bundle(source)}, endpoint)
                self.assertEqual((first["practice_id"], first["outcome"]), (1, "loss"))
                self.assertEqual(request({"command": "submit", "practice_id": 1}, endpoint),
                                 {"accepted_practice_id": 1})
                (source / "controller.py").write_text("revision = 2\n")
                second = request({**practice, "side": "p2", "files": bundle(source)}, endpoint)
                self.assertEqual((second["practice_id"], second["outcome"]), (2, "win"))
                self.assertIn("error", request({"command": "submit", "practice_id": 88}, endpoint))
                files = {**bundle(source), "../escaped": b64encode(b"no").decode()}
                self.assertIn("error", request({**practice, "side": "p1", "files": files}, endpoint))
                asyncio.run(training.stop(None))
                self.assertIn("error", request({"command": "submit", "practice_id": 2}, endpoint))
            self.assertEqual(training.selected, 1)
            self.assertEqual((root / "practice/0001/controller/controller.py").read_text(), "revision = 1\n")
            self.assertFalse((root / "practice/0003/escaped").exists())

    def test_schedule_score_and_forfeits(self):
        rows = arena.schedule(["gamma", "alpha", "beta"])
        self.assertEqual(len(rows), 6)
        with self.assertRaises(ValueError):
            match_round_count({**rows[0], "league": "speedrun"})
        for name in ("alpha", "beta", "gamma"):
            self.assertEqual(sum(row["p1"] == name for row in rows), 2)
            self.assertEqual(sum(row["p2"] == name for row in rows), 2)
        draw = {"points": [[n, 100, 100, 3600] for n in (1, 2, 3)], "forfeits": []}
        board = arena.report(rows, [draw] * 6, {})
        self.assertEqual(board["standings"], [{"rank": 1, "controllers": ["alpha", "beta", "gamma"]}])
        win = {"points": [[1, 100, 0, 3600], [2, 40, 0, 100], [3, 0, 400, 500]], "forfeits": []}
        board = arena.report(rows, [win, {**draw, "forfeits": ["beta"]}, *([draw] * 4)], {})
        self.assertEqual(board["controllers"]["alpha"]["points"], 8)
        self.assertEqual(board["controllers"]["alpha"]["round_difference"], 1)
        self.assertEqual(board["controllers"]["alpha"]["hp_difference"], -260)
        self.assertEqual(board["matches"][1]["match_points"], {"beta": 0, "alpha": 3})
        with self.assertRaises(ValueError):
            arena.report(rows, [draw] * 5, {})

    def test_frozen_roster_rejects_code_changes_and_symlinks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in ("alpha", "beta"):
                source = root / name / "submission"
                source.mkdir(parents=True)
                (source / "controller.py").write_text("class AI: pass\n")
                (source.parent / "submission.json").write_text(json.dumps({
                    "profile": ARENA_PROFILE, "sha256": snapshot(source), "model": {},
                }))
            event = root / "event"
            rows = arena.plan(event, [(name, root / name) for name in ("alpha", "beta")])
            self.assertEqual(arena.frozen(event)[0], rows)
            (event / "controllers/alpha/controller.py").write_text("changed\n")
            with self.assertRaisesRegex(ValueError, "controller files changed"):
                arena.frozen(event)
            source = root / "alpha/submission"
            (source / "link.py").symlink_to(source / "controller.py")
            with self.assertRaises(ValueError):
                snapshot(source)

    def test_verifier_separates_forfeit_from_invalid_engine_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            point_file = root / "engine/log/point/match.csv"
            point_file.parent.mkdir(parents=True)
            point_file.write_text("1,10,20,100\n2,10,20,100\n3,10,20,100\n")
            points = [[number, 10, 20, 100] for number in (1, 2, 3)]
            match = arena.schedule(["alpha", "beta"])[0]
            callbacks = {side: {"callbacks": 300, "controller_disconnected": side == "2",
                                "round_results": points} for side in ("1", "2")}
            result = root / "match-result.json"
            result.write_text(json.dumps({"points": points, "callbacks": callbacks}))
            (root / "controller-exits.json").write_text('{"1": 0, "2": 1}')
            self.assertEqual(verify_evidence(root, match)["forfeits"], ["beta"])
            callbacks["2"]["round_results"] = points[:2]
            result.write_text(json.dumps({"points": points, "callbacks": callbacks}))
            with self.assertRaisesRegex(ValueError, "native round callbacks disagree"):
                verify_evidence(root, match)

    def test_replay_export_binds_native_recording_to_score(self):
        rounds = match_rounds({"rounds": [[1, 0, 300, 1], [2, 400, 0, 1], [3, 400, 400, 1]]})
        data = bytearray(pack(">6i", -1, 400, 0, -1, 400, 0) + bytes(120))
        for row in rounds:
            offset = 24 + (row["round"] - 1) * 40
            pack_into(">i", data, offset + 3, row["p1_hp"])
            pack_into(">i", data, offset + 23, row["p2_hp"])
        pack_into(">i", data, 27, -5)  # Native replay retains damage below zero.
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "match.dat"
            path.write_bytes(data)
            check_recording(path, rounds)
            with self.assertRaisesRegex(ValueError, "verified round 1"):
                check_recording(path, [{**rounds[0], "p2_hp": 299}, *rounds[1:]])
            pack_into(">i", data, 8, 3)
            path.write_bytes(data)
            with self.assertRaisesRegex(ValueError, "character header"):
                check_recording(path, rounds)
            path.write_bytes(data[:-1])
            with self.assertRaisesRegex(ValueError, "replay size"):
                check_recording(path, rounds)

    def test_packet_limit_and_no_privileged_state(self):
        from pyftg.models.enums.flag import Flag
        from pyftg.protoc.service_pb2 import PlayerGameState

        native = PlayerGameState(state_flag=Flag.PROCESSING.value, is_control=True)
        native.frame_data.current_frame_number = 6
        native.non_delay_frame_data.current_frame_number = 20
        native.screen_data.SetInParent()
        native.audio_data.SetInParent()
        flag, public = public_state(native)
        self.assertEqual(flag, Flag.PROCESSING)
        self.assertEqual(public.frame_data.current_frame_number, 6)
        self.assertTrue(public.is_control)
        for field in ("non_delay_frame_data", "screen_data", "audio_data"):
            self.assertFalse(public.HasField(field))
        left, right = socket.socketpair()
        with left, right:
            send(left, public.SerializeToString())
            self.assertEqual(PlayerGameState.FromString(packet(right)), public)
            send(left, b"x" * 129)
            with self.assertRaises(ValueError):
                packet(right, 128)

    def test_relay_passes_native_events_and_returns_only_keys(self):
        from pyftg.models.enums.flag import Flag
        from pyftg.protoc.message_pb2 import GrpcKey
        from pyftg.protoc.service_pb2 import PlayerGameState

        engine, trusted_engine = socket.socketpair()
        player, trusted_player = socket.socketpair()
        with engine, trusted_engine, player, trusted_player, ThreadPoolExecutor() as pool:
            for sock in (engine, trusted_engine, player, trusted_player):
                sock.settimeout(2)
            future = pool.submit(relay, trusted_engine, trusted_player)
            for flag in (Flag.INITIALIZE, Flag.PROCESSING, Flag.GAME_END):
                message = PlayerGameState(state_flag=flag.value)
                if flag == Flag.PROCESSING:
                    message.audio_data.SetInParent()
                if flag == Flag.GAME_END:
                    message.round_result.current_round = 3
                    message.round_result.remaining_hps.extend([300, 0])
                    message.round_result.elapsed_frame = 100
                engine.sendall(b"\1")
                send(engine, message.SerializeToString())
                self.assertEqual(receive(player, 1), b"\1")
                public = PlayerGameState.FromString(packet(player))
                self.assertEqual(public.state_flag, flag.value)
                self.assertFalse(public.HasField("audio_data"))
                if flag == Flag.PROCESSING:
                    key = GrpcKey()
                    key.A = True
                    send(player, key.SerializeToString())
                    self.assertEqual(GrpcKey.FromString(packet(engine)), key)
            engine.sendall(b"\0")
            self.assertEqual(receive(player, 1), b"\0")
            self.assertEqual(future.result(), {"callbacks": 1, "controller_disconnected": False,
                                               "round_results": [[3, 300, 0, 100]]})


if __name__ == "__main__":
    unittest.main()
