"""Rank trusted Harbor GameRecords jobs for LSY Drone Racing on one frozen test panel."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "game_first_exam/benchmarks/lsy_drone_racing"))
from metric_rules import rank_key, score

TASK = "lsy-drone-racing-level2-i01-standard"


def read_job(job):
    summary = json.loads((job / "game-report/summary.json").read_text())
    trials = [t for t in summary["trials"] if t["task"] == TASK]
    if len(trials) != 1 or trials[0]["valid"] is not True:
        raise ValueError(f"{job}: expected one valid LSY trial")
    trial = trials[0]
    verifier = job / trial["trial"] / "verifier"
    event = json.loads((verifier / "event.json").read_text())
    reward = json.loads((verifier / "reward.json").read_text())
    metrics = score(event["results"])
    if (metrics != trial["native_metrics"] or reward["infra_error"] != 0
            or reward["success"] != metrics["qualified"] or trial["success"] != metrics["qualified"]
            or reward["primary_score"] != metrics["completion_rate"]
            or any(event[k] != v for k, v in metrics.items())):
        raise ValueError(f"{job}: inconsistent score or invalid reward")
    if trial["primary_score"] != metrics["completion_rate"]:
        raise ValueError(f"{job}: inconsistent trial score")
    files = event["files"]
    if files is None:
        if any(r["status"] != "no_entry" for r in event["results"]):
            raise ValueError(f"{job}: missing submission evidence")
    else:
        directory = verifier.parent / "artifacts/app/output/submission"
        if ("controller.py" not in files or any(r["status"] == "no_entry" for r in event["results"])
                or directory.is_symlink()):
            raise ValueError(f"{job}: inconsistent submission")
        actual = {}
        for path in directory.rglob("*"):
            if path.is_symlink() or not (path.is_file() or path.is_dir()):
                raise ValueError(f"{job}: invalid archived file")
            if path.is_file():
                with path.open("rb") as stream:
                    actual[path.relative_to(directory).as_posix()] = hashlib.file_digest(stream, "sha256").hexdigest()
        if files != actual:
            raise ValueError(f"{job}: archived submission mismatch")
    if hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest() != event["source_sha256"]:
        raise ValueError(f"{job}: inconsistent submission digest")
    identity = (trial["digest"], event["practice"]["instance_sha256"], event["panel_sha256"])
    if not re.fullmatch("sha256:[0-9a-f]{64}", identity[0]) or not all(
            re.fullmatch("[0-9a-f]{64}", h) for h in identity[1:] + (event["source_sha256"],)):
        raise ValueError(f"{job}: missing or invalid digests")
    return identity, dict(job=job.name, source_sha256=event["source_sha256"], **metrics)


def leaderboard(jobs):
    entries = [read_job(job) for job in jobs]
    if len({identity for identity, _ in entries}) != 1:
        raise ValueError("compare only jobs with identical task, instance and seed panel")
    if len({row["job"] for _, row in entries}) != len(entries):
        raise ValueError("use a distinct job name for each entry")
    ranked, unqualified = [], []
    for _, row in entries:
        (ranked if row["qualified"] else unqualified).append(row)
    ranked.sort(key=lambda row: (rank_key(row), row["job"]))
    previous = None
    for i, row in enumerate(ranked, 1):
        key = rank_key(row)
        if key != previous:
            rank = i
        row["rank"] = rank
        previous = key
    digest, instance, panel = entries[0][0]
    return dict(task_digest=digest, instance_sha256=instance, panel_sha256=panel,
                ranked=ranked, unqualified=unqualified)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jobs", nargs="+", type=Path)
    try:
        print(json.dumps(leaderboard(parser.parse_args().jobs), indent=2, allow_nan=False))
    except (OSError, KeyError, TypeError, ValueError) as exc:
        parser.error(str(exc))
