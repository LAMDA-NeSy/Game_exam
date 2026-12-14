"""Compare trusted RTS Harbor trials, or schedule their sealed programs offline."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "game_first_exam/benchmarks/rtsarena"
TASK = ROOT / "game_first_exam/tasks/rtsarena/rts-arena-duel-i01-standard"
sys.path.insert(0, str(BENCH))
from metric_rules import score


def read(path):
    return json.loads(path.read_bytes())


def entry(trial):
    result = read(trial / "result.json")
    record = trial / "artifacts/data/final.json"
    data = read(record)
    if (
        result["trial_name"] != data["trial"]
        or result["source"] != "rtsarena"
        or result["task_name"].split("/")[-1] != TASK.name
        or data["instance_sha256"]
        != hashlib.sha256((TASK / "tests/instance.json").read_bytes()).hexdigest()
        or data["protocol"] != "rts-arena-program/1.0"
        or data["sealed"] is not True
    ):
        raise ValueError("wrong task or trial")
    if (
        data["sha256"] is not None
        and data["sha256"] != hashlib.sha256(data["source"].encode()).hexdigest()
    ):
        raise ValueError("controller changed")
    return data


def require_same_task(trials):
    checksums = {read(trial / "result.json").get("task_checksum") for trial in trials}
    if len(checksums) != 1 or not all(checksums):
        raise ValueError("require a single Harbor task checksum")


def ranking(trials):
    require_same_task(trials)
    rows = []
    seen = set()
    for trial in trials:
        data = entry(trial)
        if data["trial"] in seen:
            raise ValueError("duplicate trial")
        seen.add(data["trial"])
        metrics = read(trial / "verifier/metrics.json")
        if not metrics["result_valid"] or metrics["infra_error"]:
            raise ValueError("invalid trial")
        if data["sha256"] is None:
            if (
                metrics["status"] != "NO_ENTRY"
                or metrics["primary_score"] != 0
                or data["source"]
            ):
                raise ValueError("inconsistent no entry")
            rows.append(
                dict(
                    trial=data["trial"],
                    status="NO_ENTRY",
                    rank=None,
                    weighted_win_rate=0,
                )
            )
            continue
        event = read(trial / "verifier/solo/event.json")
        if event["entries"] != [
            {k: data[k] for k in ("trial", "sha256", "instance_sha256")}
        ]:
            raise ValueError("entry mismatch")
        summary = score(event["games"])
        if (
            summary != event["scores"]
            or summary != metrics["native_metrics"]
            or metrics["primary_score"] != summary["weighted_win_rate"]
        ):
            raise ValueError("score mismatch")
        rows.append(
            dict(trial=data["trial"], status="GRADED", sha256=data["sha256"], **summary)
        )
    rows.sort(key=lambda row: (row["status"] == "NO_ENTRY", -row["weighted_win_rate"]))
    for i, row in enumerate(rows):
        if row["status"] == "GRADED":
            row["rank"] = (
                i + 1
                if not i or row["weighted_win_rate"] != rows[i - 1]["weighted_win_rate"]
                else rows[i - 1]["rank"]
            )
    return rows


def pair(trials, out, image):
    if len(trials) != 2:
        raise ValueError("supply exactly two independent trials")
    require_same_task(trials)
    entries = [entry(p) for p in trials]
    if entries[0]["trial"] == entries[1]["trial"] or not all(
        e["sha256"] for e in entries
    ):
        raise ValueError("two independent submissions required")
    out = out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    with tempfile.TemporaryDirectory() as directory:
        for label, data in zip("AB", entries):
            (Path(directory) / f"{label}.json").write_text(json.dumps(data))
        cmd = [
            "docker",
            "run",
            "--rm",
            "--pull=never",
            "--network",
            "none",
            "--read-only",
            "--cap-drop=ALL",
            "--security-opt=no-new-privileges",
            "--cpus",
            "2",
            "--memory",
            "1g",
            "--pids-limit",
            "64",
            "--tmpfs",
            "/tmp",
            "--user",
            f"{os.getuid()}:{os.getgid()}",
            "-v",
            f"{BENCH}:/srv:ro",
            "-v",
            f"{directory}:/entries:ro",
            "-v",
            f"{out}:/results",
            "-w",
            "/srv",
            image,
            "python",
            "tournament.py",
            "/entries/A.json",
            "/entries/B.json",
            "--out",
            "/results/paired",
        ]
        subprocess.run(cmd, check=True, timeout=1200)
    event = read(out / "paired/event.json")
    return score(event["games"], paired=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=["solo", "pair"])
    p.add_argument("trials", type=Path, nargs="+")
    p.add_argument("--out", type=Path)
    p.add_argument("--image", default="game-tests:rtsarena")
    args = p.parse_args()
    if args.mode == "pair" and args.out is None:
        p.error("pair needs --out")
    result = (
        ranking(args.trials)
        if args.mode == "solo"
        else pair(args.trials, args.out, args.image)
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
