"""Multi-focal smoke protocol checks without the native engine or Docker."""
import base64
from contextlib import redirect_stdout
from contextlib import ExitStack
import io
import json
from pathlib import Path
import socket
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
BENCHMARK = ROOT / "game_first_exam/benchmarks/meltingpot"
sys.path[:0] = [str(BENCHMARK / "multifocal"), str(BENCHMARK)]
from match import public_packets
from match_profile import SCENARIOS, SEAT_BUILD_TIMEOUT, SEAT_EXECUTION_TIMEOUT, profile, seats
from online import Online
import run
from seat_client import SeatClient
from wire import ACTION, ControllerFailure, joint_actions


class MultifocalProtocol(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        pairs = [socket.socketpair(type=socket.SOCK_SEQPACKET) for _ in range(3)]
        self.sim, self.seats = zip(*(tuple(stack.enter_context(s) for s in pair) for pair in pairs))

    def test_each_packet_has_only_its_own_native_view_and_reward(self):
        timestep = SimpleNamespace(
            observation=[{"RGB": np.full((88, 88, 3), seat, dtype=np.uint8), "READY_TO_SHOOT": seat / 4}
                         for seat in range(3)],
            reward=[-1, 0, 2],
            discount=1,
            first=lambda: False,
        )
        for seat, packet in enumerate(public_packets(timestep, 7, 3)):
            view = json.loads(packet)
            self.assertEqual(set(view), {"actions", "discount", "image_png_base64", "READY_TO_SHOOT",
                                         "reward", "role", "tick"})
            rgb = np.array(Image.open(io.BytesIO(base64.b64decode(view["image_png_base64"]))))
            np.testing.assert_array_equal(rgb, timestep.observation[seat]["RGB"])
            self.assertEqual((view["reward"], view["READY_TO_SHOOT"], view["tick"]),
                             (timestep.reward[seat], seat / 4, 7))

    def test_joint_actions_order_and_stale_packet(self):
        messages = [b"one", b"two", b"three"]
        for action, peer in zip((2, 8, 1), self.seats):
            peer.send(ACTION.pack(4, action))
        self.assertEqual(joint_actions(self.sim, messages, 4, 9, 1), [2, 8, 1])
        self.assertEqual([peer.recv(32) for peer in self.seats], messages)
        self.seats[0].send(ACTION.pack(5, 2))
        self.seats[1].send(ACTION.pack(4, 8))
        self.seats[2].send(ACTION.pack(5, 1))
        with self.assertRaises(ControllerFailure) as error:
            joint_actions(self.sim, messages, 5, 9, 1)
        self.assertEqual((error.exception.seat, error.exception.reason), (1, "invalid_action"))

    def test_missing_reply_is_bounded_and_does_not_become_a_noop(self):
        self.seats[0].send(ACTION.pack(0, 0))
        with self.assertRaises(ControllerFailure) as error:
            joint_actions(self.sim, [b"view"] * 3, 0, 9, .15)
        self.assertEqual((error.exception.seat, error.exception.reason), (1, "action_timeout"))

    def test_online_seats_get_own_view_and_one_action_per_tick(self):
        with tempfile.TemporaryDirectory() as temp:
            online = Online(2, Path(temp), profile("clean_up_7", mode="online"))
            online.update(0, [b'{"seat_view":0}', b'{"seat_view":1}'])
            observe = {"op": "observe"}
            self.assertFalse(online.dispatch(0, observe)["ready"])
            self.assertFalse(online.dispatch(1, observe)["ready"])
            online.ready([b'{"seat_view":0}', b'{"seat_view":1}'])
            self.assertEqual(online.dispatch(1, observe)["observation"], {"seat_view": 1})
            self.assertEqual(online.dispatch(0, observe)["observation"], {"seat_view": 0})
            action = {"op": "submit", "step": 0, "action": "FORWARD"}
            self.assertTrue(online.dispatch(0, action)["accepted"])
            self.assertTrue(online.dispatch(0, action)["accepted"])
            self.assertIn("error", online.dispatch(0, {**action, "action": "NOOP"}))
            self.assertTrue(online.dispatch(1, {**action, "action": "NOOP"})["accepted"])
            self.assertEqual(online.actions(), [1, 0])
            online.update(1, [b'{"seat_view":0}', b'{"seat_view":1}'])
            self.assertTrue(online.dispatch(0, action)["accepted"])
            self.assertEqual(online.submissions, {})
            online.tick_deadline = 0
            self.assertIn("expired", online.dispatch(0, {**action, "step": 1})["error"])

    def test_startup_budget_allows_harbor_build_and_preserves_match_time(self):
        settings = profile("clean_up_7", mode="online")
        self.assertGreater(settings["connect_timeout_s"], SEAT_BUILD_TIMEOUT)
        self.assertGreater(SEAT_EXECUTION_TIMEOUT, settings["connect_timeout_s"] + settings["match_timeout_s"])

    def test_timeout_identifies_pending_seats_without_blaming_a_shared_deadline(self):
        with tempfile.TemporaryDirectory() as temp:
            game = Online(2, Path(temp), profile("clean_up_7", mode="online"))
            for reason, submitted, expected_seat in (
                ("match_timeout", {0: 0}, None), ("action_timeout", {0: 0}, 1),
                ("action_timeout", {}, None), ("connect_timeout", {}, None),
            ):
                with self.subTest(reason=reason, submitted=submitted), game.changed:
                    with self.assertRaises(ControllerFailure) as error:
                        game._wait(submitted, 0, reason)
                    self.assertEqual(error.exception.seat, expected_seat)
                    self.assertEqual(error.exception.pending_seats, sorted(set(range(2)) - submitted.keys()))

    def test_client_reads_only_its_terminal_view_after_simulator_exits(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            settings = profile("clean_up_7", mode="online")
            for seat in seats(settings):
                (base / str(seat)).mkdir()
            game = Online(2, base, settings)
            with ExitStack() as stack:
                game.listen(stack, base)
                game.finish(base, 3, [b'{"seat_view":0}', b'{"seat_view":1}'], "native_terminated")
            client = SeatClient(base / "1")
            final = client.observe()
            self.assertTrue(final["done"])
            self.assertEqual(final["observation"], {"seat_view": 1})
            self.assertEqual(client.step("NOOP", 2), final)
            client.terminal_path.unlink()
            with patch("seat_client.time.sleep") as sleep:
                with self.assertRaisesRegex(ConnectionError, "disconnected"):
                    client.observe()
                sleep.assert_not_called()

    def test_cli_exit_status_reports_native_completion_even_for_zero_score(self):
        for score, expected in ((None, 1), (0.0, 0)):
            result = dict(reason="controller_failure" if score is None else "native_terminated", steps=1,
                          controller_failure=None, focal_returns=[0.0], focal_per_capita_return=score)
            with patch.object(sys, "argv", ["run.py", "/tmp/opencode/mock-clean-up"]), \
                    patch.object(run, "run", return_value=result), redirect_stdout(io.StringIO()):
                self.assertEqual(run.main(), expected)

    def test_effective_seat_options_are_frozen_without_inheriting_credentials(self):
        from importlib.util import find_spec
        from unittest.mock import patch
        import os

        if find_spec("harbor") is None:
            self.skipTest("Harbor is not installed in the simulator test container")
        from seat_harbor import freeze_seat_profiles, seat_profiles

        file = ROOT / "configs/harbor/claude-deepseek-cleanup.json"
        profiles = seat_profiles({0: file, 1: file}, 2)
        with patch.dict(os.environ, {"CLAUDE_CODE_EFFORT_LEVEL": "medium", "CLEANUP_SLOT_1_EFFORT": "high",
                                     "CLAUDE_CODE_MAX_TURNS": "12", "ANTHROPIC_API_KEY": "secret-marker"}):
            frozen = freeze_seat_profiles(profiles, {1: {"CLAUDE_CODE_EFFORT_LEVEL": "CLEANUP_SLOT_1_EFFORT"}})
        self.assertEqual(frozen[0]["kwargs"]["reasoning_effort"], "medium")
        self.assertEqual(frozen[1]["kwargs"]["reasoning_effort"], "high")
        self.assertIsNone(frozen[1]["kwargs"]["max_turns"])
        self.assertNotIn("secret-marker", json.dumps(frozen))


def check_native_registry():
    from adapter import open_native

    for name, (count, _) in SCENARIOS.items():
        settings = profile(name)
        with open_native(settings) as (env, timestep, bots):
            assert timestep.first() and len(timestep.observation) == count
            assert len(bots) == 7 - count
            assert len(env.step([0] * len(seats(settings))).reward) == count
        print(name, count, "focal seats")

if __name__ == "__main__":
    if sys.argv[1:] == ["--native"]:
        check_native_registry()
    else:
        unittest.main()
