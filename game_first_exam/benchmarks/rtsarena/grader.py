"""Read the trusted seal, never the mutable main workspace."""

import json
from pathlib import Path
from adapter import digest, PROTOCOL
from tournament import load, run


def grade(path, instance, out):
    entry = json.loads(path.read_text())
    if (
        entry["instance_sha256"] != digest(instance.read_bytes())
        or entry["protocol"] != PROTOCOL
        or entry["sealed"] is not True
        or not 0 <= entry["practice_ticks"] <= 450000
    ):
        raise ValueError("bad evidence")
    if not entry["source"] and entry["sha256"] is None:
        return dict(
            success=0,
            steps=0,
            native_metrics={"weighted_win_rate": 0},
            primary_score=0,
            status="NO_ENTRY",
        )
    clock = entry["clock"]
    if (
        not clock["started"] - 1
        <= entry["accepted"]
        <= min(clock["started"] + 1801, clock["ended"] + 1)
    ):
        raise ValueError("outside trial")
    result = run([load(path)], out / "solo")
    metrics = result["scores"]
    return dict(
        success=int(not metrics["technical_losses"]),
        steps=12,
        native_metrics=metrics,
        primary_score=metrics["weighted_win_rate"],
        status="GRADED",
    )


if __name__ == "__main__":
    out = Path("/logs/verifier")
    try:
        metrics = grade(Path("/data/final.json"), Path("/tests/instance.json"), out)
        metrics.update(
            infra_error=0, result_valid=True, primary_metric="weighted_win_rate"
        )
    except Exception as error:
        (out / "metrics.json").write_text(
            json.dumps(
                dict(success=0, infra_error=1, result_valid=False, error=str(error))
            )
        )
        raise
    (out / "metrics.json").write_text(json.dumps(metrics, indent=2))
    (out / "reward.json").write_text(
        json.dumps({k: v for k, v in metrics.items() if type(v) in (int, float)})
    )
    (out / "reward.txt").write_text(str(metrics["primary_score"]) + "\n")
