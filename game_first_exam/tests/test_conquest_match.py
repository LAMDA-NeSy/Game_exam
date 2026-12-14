"""Host-only match checks. Test fixtures never execute participant programs."""
import gzip
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from conquest_match import PROGRAM, TASKS, schedule, sha, stage, score, verify

TASK = TASKS / "conquest-championship-i01-standard"
SEEDS = json.loads((TASK / "tests/instance.json").read_bytes())["official_seeds"]


def save(p, obj):
    p.write_text(json.dumps(obj))


class Match(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.trials = {}
        for name in ("A", "B"):
            trial = self.base / ("trial-" + name)
            self.trials[name] = trial
            verifier = trial / "verifier"
            verifier.mkdir(parents=True)
            save(trial / "lock.json", dict(task=dict(name=TASK.name, digest=(TASK / "DIGEST").read_text().strip()),
                                          agent=dict(name="test", model_name=name), timeout_multiplier=1))
            save(trial / "result.json", dict(verifier_result=dict(rewards=dict(infra_error=0))))
            save(verifier / "metrics.json", dict(result_valid=True, infra_error=0, native_metrics=dict(submission_present=1)))
            bot = verifier / "frozen-bot.js"
            bot.write_text("// " + name)
            source = sha(bot)
            save(verifier / "event.json", dict(protocol=PROGRAM, family="championship", trial=trial.name, clock=dict(trial=trial.name, started=1, ended=2), practice_used=0, development_s=1800,
                 status="complete" if source else "no_entry", source_sha256=source,
                 instance_sha256=sha(TASK / "tests/instance.json"), submission_present=1))
        self.entries = self.base / "entries"

    def test_tampered_submission(self):
        (self.trials["A"] / "verifier/frozen-bot.js").write_text("replacement")
        with self.assertRaisesRegex(ValueError, "invalid frozen file"):
            stage(self.trials, self.entries, TASK)

    def test_repeated_trial(self):
        with self.assertRaisesRegex(ValueError, "duplicate trial"):
            stage({**self.trials, "A": self.trials["B"]}, self.entries, TASK)

    def test_different_budget(self):
        path = self.trials["A"] / "lock.json"
        save(path, {**json.loads(path.read_text()), "timeout_multiplier": 2})
        with self.assertRaisesRegex(ValueError, "budget"):
            stage(self.trials, self.entries, TASK)

    def test_three_entries(self):
        with self.assertRaisesRegex(ValueError, "two agents"):
            stage({**self.trials, "C": self.trials["A"]}, self.entries, TASK)

    def test_missing(self):
        trial = self.trials["B"] / "verifier"
        info = json.loads((trial / "event.json").read_bytes())
        save(trial / "event.json", dict(info, status="no_entry", source_sha256=None))
        save(trial / "metrics.json", dict(result_valid=True, infra_error=0,
                                          native_metrics=dict(submission_present=0)))
        stage(self.trials, self.entries, TASK)
        report = self.base / "report"
        report.mkdir()
        save(report / "report.json", dict(status="missing_submission", missing=["B"]))
        verify(self.base)
        self.assertFalse((self.entries / "B/frozen-bot.js").exists())

    def test_evidence(self):
        stage(self.trials, self.entries, TASK)
        report = self.base / "report"
        report.mkdir()
        hashes = {n:sha(self.entries/n/"frozen-bot.js") for n in self.trials}
        games = schedule(["A","B"], SEEDS)
        save(report/"schedule.json", dict(games=games, hashes=hashes))
        for game in games:
            stem = "game-%04d" % game["id"]
            log = report/(stem+".log.gz")
            log.write_bytes(gzip.compress((";"*9+str(game["seed"])+"\n---// GAME ENDED //---\nPLR2;0;0;35;104;26\n").encode()))
            game.update(hashes=[hashes[n] for n in game["players"]], winner="PLR2", raw_winner="PLR2",
                        tournament_winner="PLR2", reason="elimination", regions=[0,35], armies=[0,104],
                        rounds=26, faults={}, replay=log.name, replay_sha256=sha(log))
            save(report/(stem+".json"),game)
        result = dict(status="complete", games=games, **score(["A","B"],games))
        save(report/"report.json",result)
        verify(self.base)
        games[0]["winner"]="PLR1"
        save(report/"game-0000.json",games[0])
        save(report/"report.json",result)
        with self.assertRaisesRegex(ValueError, "verdict"):
            verify(self.base)


if __name__ == "__main__":
    unittest.main()
