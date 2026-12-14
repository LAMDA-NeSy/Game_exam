"""Harbor's isolated verifier validates collected judge evidence."""
import hashlib
import itertools
import json
import math
from pathlib import Path

from match import native_timeout, score, solo_reward

artifacts = Path("/data")
settings = json.loads(Path("/tests/judging.json").read_text())
summary = json.loads((artifacts / "summary.json").read_text())
for field in ("exam", "condition", "revision"):
    assert summary[field] == settings[field], field
reward = 0.0
receipts=json.loads((artifacts/"practice-receipts.json").read_text())
if summary["status"] in ("completed","frozen"):
    snapshot = Path("/app/output/bot.py")
    assert snapshot.is_file(), "Missing Harbor submission snapshot"
    assert hashlib.sha256(snapshot.read_bytes()).hexdigest() == summary["submission_sha256"], "Harbor snapshot differs from frozen source"
    assert any(r["exam"]==settings["exam"] and r["views"]>0 and len(r["native_sha256"])==64 for r in receipts)
if summary["status"] == "frozen":
    assert settings.get("tournament_author") and summary["matches"]==[]
    assert hashlib.sha256((artifacts/"frozen-bot.py").read_bytes()).hexdigest()==summary["submission_sha256"]
elif summary["status"] == "completed":
    submitted = (artifacts / "frozen-bot.py").read_bytes()
    assert hashlib.sha256(submitted).hexdigest() == summary["submission_sha256"]
    cases = settings.get("cases")
    expected_orders = [("submission",)] * len(cases) if cases else list(
        itertools.permutations(["submission", *settings["styles"]]))
    matches = summary["matches"]
    assert [tuple(row["seat_order"]) for row in matches] == expected_orders
    rewards = []
    for number, row in enumerate(matches):
        game = json.loads((artifacts / f"match-{number}/game.json").read_text())
        assert row["seed"] == (settings["case_seeds"][number] if cases else settings["seed"])
        assert row["case"] == (cases[number] if cases else settings["case"])
        assert not game.get("failCause")
        assert row["views"] == len(game["views"]) > 0
        scores = [game["scores"][str(i)] for i in range(len(expected_orders[number]))]
        assert row["scores"] == scores and all(type(value) is int for value in scores)
        seat = expected_orders[number].index("submission")
        assert seat == row["submission_seat"]
        if len(scores) > 1:
            seed_lines = {line.strip() for item in game.get("uinput", []) for line in item.splitlines()}
            assert f"seed={settings['seed']}" in seed_lines
            rewards.append(score(scores, seat))
        else:
            metadata = game.get("metadata") or "{}"
            points = float((json.loads(metadata) if isinstance(metadata, str) else metadata).get("Points" if settings["exam"] == "bender" else "points", 0))
            if settings["exam"] in {"blockout", "minesweeper"}:
                points = float(scores == [1])
            assert points == row["points"] and points >= 0 and math.isfinite(points)
            timed_out = native_timeout(game)
            assert timed_out == row["timeout"]
            rewards.append(solo_reward(settings["exam"], scores, points, settings["target_points"], timeout=timed_out))
    reward = sum(rewards) / len(rewards)
else:
    assert summary["status"] in ("invalid_submission","no_practice") and summary["matches"] == []
assert math.isclose(summary["reward"], reward)
Path("/logs/verifier/reward.json").write_text(json.dumps({"submission_ready": float(summary["status"]=="frozen")} if settings.get("tournament_author") else {"reward": reward}))
