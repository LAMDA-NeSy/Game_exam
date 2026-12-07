"""Test the submission budget and selection without Docker or model calls."""
import asyncio
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
from ale_attempts import SECONDS, Session


class ALEAttemptTests(unittest.TestCase):
    def test_best_score_and_frozen_attempts(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            scores = iter((0.25, 0.8, 0.5))

            def execute(attempt, deadline):
                self.assertEqual((attempt / "controller.py").stat().st_mode & 0o777, 0o444)
                self.assertEqual(deadline, session.deadline)
                score = next(scores)
                sim = attempt / "sim"
                sim.mkdir()
                (sim / "final.json").write_text(json.dumps({"score": score}))
                return {"primary_score": score}

            session = Session(root, execute)
            with self.assertRaisesRegex(ValueError, "closed"):
                session.submit(b"pass")
            asyncio.run(session.start(None))
            self.assertEqual(SECONDS, 1200)
            for number, score in enumerate((0.25, 0.8, 0.8), 1):
                result = session.submit(f"# revision {number}\n".encode())
                self.assertEqual(result["attempts_remaining"], 3 - number)
                self.assertEqual(result["best_score"], score)
            with self.assertRaisesRegex(ValueError, "three attempts"):
                session.submit(b"pass")
            self.assertEqual((root / "attempts/attempt-1/controller.py").read_bytes(), b"# revision 1\n")
            self.assertEqual(len({row["controller_sha256"] for row in session.attempts}), 3)
            asyncio.run(session.stop(None))
            self.assertEqual(json.loads((root / "final.json").read_text()), {"score": 0.8})
            with self.assertRaisesRegex(ValueError, "closed"):
                session.submit(b"pass")


if __name__ == "__main__":
    unittest.main()
