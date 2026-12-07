"""Frozen GameBench replays and native parity checks."""
import importlib.util
import json
import random
import sys
import tempfile
import unittest
from pathlib import Path

GAME = Path(__file__).resolve().parents[1]
BENCHMARKS = GAME / "benchmarks"
sys.path[:0] = [str(GAME / "runtime"), str(BENCHMARKS / "gamebench"),
                str(BENCHMARKS / "gamebench/native"), str(BENCHMARKS / "santorini"),
                str(GAME.parent / "scripts")]

from api.classes import Action, Agent
from game_schemas import register_schemas
from games.hive.game import HiveGame
from games.santorini.santorini import Santorini
from grade import grade
from match_server import GameBenchGame
from santorini_search import choices, search_position
from server import InvalidAction


def load(benchmark, file):
    spec = importlib.util.spec_from_file_location(f"{benchmark}_{file}", BENCHMARKS / benchmark / f"{file}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class GameBenchTests(unittest.TestCase):
    def test_frozen_references_and_evidence(self):
        register_schemas()
        for benchmark in ("santorini", "hive"):
            factory = load(benchmark, "adapter").Adapter
            metrics = load(benchmark, "metric_rules").validate_metrics
            tasks = sorted((GAME / "tasks" / benchmark).glob("*-standard"))
            self.assertEqual(len(tasks), 3)
            for task in tasks:
                with self.subTest(task=task.name), tempfile.TemporaryDirectory() as tmp:
                    instance = json.loads((task / "tests/instance.json").read_text())
                    reference = json.loads((task / "solution/actions.json").read_text())
                    game = GameBenchGame.open(factory, instance, None, tmp)
                    initial = game.adapter.fingerprint()
                    self.assertEqual(initial, instance["initial_state_sha256"])
                    self.assertEqual(initial, factory(instance).fingerprint())
                    self.assertEqual(game.observe()["observation"], game.observe()["observation"])
                    self.assertEqual(game.adapter.frame().shape, (512, 512, 3))
                    self.assertEqual(game.adapter.fingerprint(), initial)
                    with self.assertRaises(InvalidAction):
                        game.submit({"action": "unknown", "expected_step": 0, "request_id": "bad"})
                    self.assertEqual(game.steps, 0)
                    for index, action in enumerate(reference):
                        request = {"action": action, "expected_step": index, "request_id": str(index)}
                        response = game.submit(request)
                        self.assertEqual(game.submit(request), response)
                    self.assertTrue(response["done"])
                    self.assertEqual(response["observation"]["outcome"], "win")
                    self.assertEqual(grade(game.final, instance, metrics)["primary_score"], 1)
                    self.assertEqual(game.final["metrics"]["native_returns"][instance["seat"]], 1)
                    self.assertIsNone(json.loads((Path(tmp) / "recording.json").read_text())["render_error"])
                    self.assertGreater((Path(tmp) / "replay.mp4").stat().st_size, 0)
                    game.close()

    def test_hive_two_stage_native_parity(self):
        adapter = load("hive", "adapter")
        game = HiveGame(image_mode=False)
        game.agent_1_kwargs = game.agent_2_kwargs = {"agent_type_id": "test"}
        game.init_game(Agent, Agent)
        randomizer = random.Random(42)
        for _ in range(24):
            if game.is_game_over():
                break
            side = game.current_player_index
            groups = game.get_available_actions(game.players[side])
            native = {}
            for group in groups:
                native.update(game.update(Action(group), game.players[side]))
            self.assertEqual(adapter.legal(game), native or {"pass": "Pass the turn"})
            action = randomizer.choice(list(adapter.legal(game)))
            searched = adapter.child_after(game, action)
            adapter.apply(game, action)
            self.assertEqual(game.board.board, searched.board.board)
            self.assertEqual(game.board.queen_bee_placed, searched.board.queen_bee_placed)
            self.assertEqual(game.turn_count, searched.turn_count)
            self.assertEqual(game.pieces_remaining, searched.pieces_remaining)

    def test_santorini_native_full_match_parity(self):
        adapter = load("santorini", "adapter").Adapter
        for task in sorted((GAME / "tasks/santorini").glob("*-standard")):
            instance = json.loads((task / "tests/instance.json").read_text())
            actions = json.loads((task / "solution/actions.json").read_text())
            env = adapter(instance)
            history = []

            class ReplayAgent(Agent):
                def take_action(self, rules, observation, available_actions, show_state):
                    expected_board, expected_ids, action = next(replay)
                    self_test.assertTrue(observation.text.endswith(expected_board))
                    self_test.assertEqual(set(available_actions.predefined), expected_ids)
                    return Action(action)

            self_test = self
            submit = env.apply

            def capture(action):
                history.append((env.native.board_string_for_agent(), set(env.options), action))
                if not env.placing():
                    before = search_position(env.board)
                    fast = dict(choices(*before))
                    native_plays = {tuple(r * 5 + c for r, c in pair): pair for pair in env.plays.values()}
                    self.assertEqual(fast.keys(), native_plays.keys())
                    for edge, coords in native_plays.items():
                        copy = env.board.copy()
                        copy.play_move(*coords)
                        if copy.winner_player_number is None:
                            self.assertEqual(fast[edge], search_position(copy))
                submit(action)

            env.apply = capture
            env.setup()
            env.rng.seed(instance["seed"])
            env.advance()
            for action in actions:
                env.step(action)
            replay = iter(history)
            native = Santorini(colored_output=False)
            native.agent_1_kwargs = native.agent_2_kwargs = {"agent_type_id": "test"}
            native.init_game(ReplayAgent, ReplayAgent)
            self.assertEqual(list(native.play()), env.returns)
            self.assertEqual(list(replay), [])

    def test_score_distinguishes_draw_from_unfinished(self):
        validate = load("hive", "metric_rules").validate_metrics
        native = {"terminated": True, "truncated": False, "success": False, "return": 0.5,
                  "metrics": {"win": 0, "native_returns": [0.5, 0.5]}}
        validate(native, {"seat": 0})
        with self.assertRaises(ValueError):
            validate({**native, "terminated": False}, {"seat": 0})
        with self.assertRaises(ValueError):
            validate({**native, "success": True}, {"seat": 0})


if __name__ == "__main__":
    unittest.main()
