"""Compare the frozen references with Melting Pot's original scenarios."""
from contextlib import closing
import json
import random
import sys
import unittest
from pathlib import Path

import numpy as np
from meltingpot.python import scenario

GAMES = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(GAMES / "benchmarks/coop-mining"), str(GAMES / "runtime")]
from adapter import Adapter
from config_schema import register_instance_schema, validate_instance, validate_spec
from contracts import Transition
import instance_schema
from instance_schema import ACTIONS, SCENARIOS
from metric_rules import validate_metrics


class MiningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        register_instance_schema(instance_schema)

    def test_native_references(self):
        for family, native_id in SCENARIOS.items():
            with self.subTest(family=family):
                task, = (GAMES / "tasks/coop-mining").glob(f"coop-mining-{family}-i*-standard")
                instance = validate_instance(json.loads((task / "tests/instance.json").read_bytes()))
                actions = json.loads((task / "solution/actions.json").read_bytes())
                length = len(actions)
                self.assertEqual(length, instance["max_steps"])
                with closing(Adapter(instance)) as adapter:
                    validate_spec(adapter.spec(), instance)
                    initial = adapter.fingerprint()
                    self.assertEqual(initial, instance["initial_state_sha256"])
                    observed = adapter.observe()
                    self.assertEqual(set(observed), {"image_png_base64", "ready_to_mine", "reward", "native_return"})
                    self.assertEqual(adapter.observe(), observed)
                    self.assertEqual(adapter.fingerprint(), initial)
                    with self.assertRaises(ValueError):
                        adapter.step("illegal")
                    self.assertEqual(adapter.fingerprint(), initial)
                    random.seed(instance["seed"])
                    with scenario.build(native_id) as env:
                        native = env.reset()
                        total = 0.0
                        for step, action in enumerate(actions, 1):
                            native = env.step([ACTIONS.index(action)])
                            reward = float(native.reward[0])
                            ended = native.last()
                            self.assertEqual(adapter.step(action), Transition(
                                reward, bool(ended and native.discount == 0), bool(ended and native.discount != 0)))
                            np.testing.assert_array_equal(adapter.rgb, native.observation[0]["RGB"])
                            self.assertEqual(adapter.ready, float(native.observation[0]["READY_TO_SHOOT"]))
                            total += reward
                            if ended:
                                self.assertEqual(step, length)
                    self.assertEqual(total, instance["target"])
                    evidence = {"metrics": adapter.metrics(), "return": total, "success": True, "steps": length}
                    validate_metrics(evidence, instance)
                    self.assertTrue(adapter.success())
                    with self.assertRaises(ValueError):
                        validate_metrics({**evidence, "return": total + 1}, instance)


if __name__ == "__main__":
    unittest.main()
