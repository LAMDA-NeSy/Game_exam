"""Check upstream reference trajectories in the simulator image.

Run with the task sim image, BILLIARDS_RECORD empty, PYTHONPATH=/srv, and the
project mounted at /repo. No network is used at runtime.
"""
import ast
import json
import re
import unittest
from pathlib import Path

from adapter import Adapter, PATTERN
from config_schema import validate_instance

TASKS = Path('/repo/game_first_exam/tasks/billiards')


class BilliardsExam(unittest.TestCase):
    def test_action_bounds(self):
        self.assertIsNotNone(re.fullmatch(PATTERN, 'shoot 06283185 5240000 +450001 -450001 1256637'))
        for bad in ('shoot 06283186 5240000 +000000 +000000 0000000',
                    'shoot 00000000 0000000 +000000 +000000 0000000',
                    'shoot 00000000 0000001 +450002 +000000 0000000',
                    'shoot 00000000 0000001 +000000 +000000 1256638'):
            self.assertIsNone(re.fullmatch(PATTERN, bad), bad)

    def test_reference_shots_and_initial_hashes(self):
        paths = sorted(TASKS.glob('*/tests/instance.json'))
        self.assertEqual(len(paths), 66)
        partial = {'threecushion-q12': 0, 'threecushion-q16': 1}
        for path in paths:
            instance = validate_instance(json.loads(path.read_text()))
            with self.subTest(task=instance['env_id']):
                oracle = (path.parents[1] / 'solution/solve.sh').read_text()
                payload = re.search(r'game\.step\((.+?), expected_step=', oracle)[1]
                engine = Adapter(instance)
                try:
                    self.assertEqual(engine.fingerprint(), instance['initial_state_sha256'])
                    self.assertEqual(engine.observe(), engine.observe())
                    self.assertTrue(engine.step(ast.literal_eval(payload)).terminated)
                    score = engine.metrics()
                    self.assertEqual(score['raw_points'],
                                     partial.get(instance['env_id'], score['max_points']))
                finally:
                    engine.close()


if __name__ == '__main__':
    unittest.main()
