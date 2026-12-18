"""Independent consistency checks over trusted sim evidence."""

import gzip
import hashlib
import json
from pathlib import Path

GATES = {
    "crossover": [158540, 341372, 535372, 631058, 837886],
    "showcase": [112124, 339204, 482743, 674159, 904159, 1049823, 1305442, 1522566],
}


def validate_metrics(final, instance):
    m = final["metrics"]
    ticks, done = final["steps"], final["success"]
    bounds = GATES[instance["family"]]
    best, k = m["best_mm"], m["passed"]
    if (
        type(k) != int
        or not 0 <= k < len(bounds)
        or type(best) != int
        or len(m["splits_ms"]) != k
    ):
        raise ValueError("invalid route evidence")
    state = m["end_reason"]
    if state not in ("finished", "timeout", "no_submission", "policy_error"):
        raise ValueError("status")
    if (
        m["race_ticks"] != ticks
        or done != m["finished"]
        or done != final["terminated"]
        or done != (state == "finished")
        or (not done and ticks == 18000) != (state == "timeout")
        or m["elapsed_ms"] != (ticks * 10 if done else None)
        or m["length_mm"] != bounds[-1]
        or m["progress"] != best / bounds[-1]
        or final["return"] != 0
        or type(m["rank_time_ms"]) is not int
        or m["rank_time_ms"] != (ticks * 10 if done else 180000)
        or type(m["progress"]) is not float
        or type(m["finished"]) is not bool
        or (done and ticks == 0)
        or (done and (best != bounds[-1] or k != len(bounds) - 1))
        or (not done and not (bounds[k - 1] if k else 0) <= best < bounds[k])
        or (state == "no_submission") != (final["submission_sha256"] is None)
        or (state == "no_submission" and (ticks or k or best))
    ):
        raise ValueError("inconsistent lap result")


def verify(folder, final, instance):
    road = json.loads((folder / "road.json").read_text())
    if (
        hashlib.sha256(
            json.dumps(road, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        != final["road_sha256"]
    ):
        raise ValueError("wrong course evidence")
    raw = (folder / "race.jsonl.gz").read_bytes()
    if hashlib.sha256(raw).hexdigest() != final["trajectory_sha256"]:
        raise ValueError("corrupt trace")
    if final["submission_sha256"]:
        sealed = json.loads((folder / "sealed.json").read_text())
        data = json.dumps(
            sealed, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode()
        if (
            hashlib.sha256(data).hexdigest() != final["submission_sha256"]
            or sealed["task"] != final["instance_sha256"]
        ):
            raise ValueError("submission mismatch")
    splits = []
    best = respawns = n = 0
    with gzip.open(folder / "race.jsonl.gz", "rt") as stream:
        for line in stream:
            i, _action, row, p = json.loads(line)
            if (
                i != n
                or row["state"]["tick"] != 300 + i
                or p < best
                or (
                    row["ms"] is not None
                    and (i != final["steps"] or not final["success"])
                )
            ):
                raise ValueError("trace order")
            if row["passed"] != len(splits):
                splits.append(i * 10)
                if row["passed"] != len(splits):
                    raise ValueError("checkpoint order")
            respawns += int(row["respawn"])
            best = p
            n += 1
    m = final["metrics"]
    if (
        n != final["steps"] + 1
        or m["splits_ms"] != splits
        or m["respawns"] != respawns
        or m["best_mm"] != best
        or row["ms"] != m["elapsed_ms"]
        or row["medal"] != m["medal"]
    ):
        raise ValueError("incomplete trace")


if __name__ == "__main__":
    p = Path("/data")
    final = json.loads((p / "final.json").read_text())
    verify(p, final, json.loads(Path("/tests/instance.json").read_text()))
