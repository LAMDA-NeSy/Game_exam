"""Ranking invariants using a synthetic complete panel and the real evidence grader."""
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import rank_minimetro as board
from server import digest


class Ranking(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plans = board.panel()

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.job = Path(tmp.name)
        (self.job / "game-provenance.json").write_text('{"status":"complete"}')
        self.config = dict(n_attempts=1, retry={"max_retries": 0}, agents=[dict(name="oracle")])
        (self.job / "config.json").write_text(json.dumps(self.config))
        (self.job / "lock.json").write_text(json.dumps(dict(retry={"max_retries": 0})))
        trials = []
        for name, (pin, i) in self.plans.items():
            path = self.job / name
            (path / "artifacts/data").mkdir(parents=True)
            lock = dict(task=dict(name=name, digest=pin), agent=dict(name="oracle"))
            (path / "lock.json").write_text(json.dumps(lock))
            score = i["seed"] + board.MAPS.index(i["family"])
            end = "agent_finished" if score else "time_limit"
            final = dict(schema=i["protocol"], finalized=True, instance_sha256=digest(i),
                         initial_state_sha256=i["initial_state_sha256"], benchmark=i["benchmark"],
                         env_id=i["env_id"], seed=i["seed"], max_steps=None, steps=400, success=bool(score),
                         elapsed_seconds=600 if not score else 30, invalid_actions=0, reason=end,
                         terminated=False, truncated=False, budget_exhausted=False, result_valid=True,
                         end_source="agent" if score else "budget", sim_error=0,
                         metrics=dict(deliveries=score, simulation_time_ms=40000))
            final["return"] = score
            (path / "artifacts/data/final.json").write_text(json.dumps(final))
            (path / "verifier").mkdir()
            rewards = {key: final[key] for key in ("steps", "return", "success", "result_valid")}
            (path / "verifier/reward.json").write_text(json.dumps(dict(rewards, primary_score=score)))
            trials.append(dict(task=name, trial=name, valid=True, digest=pin,
                               primary_score=score, steps=400, success=float(bool(score)), **{"return": score}))
        self.report = dict(complete=True, trials=trials, agent="oracle", model=None)
        mock = patch.object(board, "write_harbor_report", return_value=self.report)
        mock.start()
        self.addCleanup(mock.stop)

    def test_aggregate_and_competition_rank(self):
        row = board.score(self.job, self.plans)
        self.assertEqual(row["mean_deliveries"], 6)
        self.assertEqual([row[m] for m in board.MAPS], [4.5, 5.5, 6.5, 7.5])
        self.assertEqual((row["agent_finished"], row["time_limit"]), (39, 1))
        rows = board.rank([row, dict(row, agent="second"), dict(row, agent="third", mean_deliveries=5)])
        self.assertEqual([r["rank"] for r in rows], [1, 1, 3])
        with self.assertRaises(ValueError):
            board.rank([row, row])

    def test_native_harbor_omits_defaults_but_locks_retries(self):
        (self.job / "config.json").write_text('{"job_name":"oracle-control"}')
        self.assertEqual(board.score(self.job, self.plans)["mean_deliveries"], 6)
        (self.job / "lock.json").write_text('{"retry":{"max_retries":1}}')
        with self.assertRaises(ValueError):
            board.score(self.job, self.plans)

    def test_refuse_conflicting_verifier_reward(self):
        path = self.job / self.report["trials"][0]["trial"] / "verifier/reward.json"
        rewards = json.loads(path.read_text())
        path.write_text(json.dumps(dict(rewards, primary_score=999)))
        with self.assertRaises(ValueError):
            board.score(self.job, self.plans)

    def test_refuse_incomplete_duplicate_tampered_or_changed_budget(self):
        trials = self.report["trials"]
        for bad in (trials[:-1], trials[:-1] + trials[:1]):
            self.report["trials"] = bad
            with self.assertRaises(ValueError):
                board.score(self.job, self.plans)
        self.report["trials"] = trials
        for change in (dict(valid=False), dict(digest="bad"), dict(primary_score=999),
                       dict(exception="AgentAuthenticationError")):
            with patch.dict(trials[0], change), self.assertRaises(ValueError):
                board.score(self.job, self.plans)
        for change in (dict(agent_timeout_multiplier=2), dict(n_attempts=2),
                       dict(retry={"max_retries": 1}), dict(agents=[{"name": "nop"}])):
            (self.job / "config.json").write_text(json.dumps(dict(self.config, **change)))
            with self.assertRaises(ValueError):
                board.score(self.job, self.plans)


if __name__ == "__main__":
    unittest.main()
