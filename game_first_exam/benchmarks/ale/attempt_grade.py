"""Verify each trusted episode and score the best of up to three submissions."""
import hashlib
import json
from pathlib import Path

from grade import grade
from metric_rules import validate_metrics
from submit import ATTEMPTS


def evaluate(data, instance):
    manifest = json.loads((data / "best-of-three.json").read_text())
    if manifest["evaluation"] != "best-of-three/1.0":
        raise ValueError("unexpected evaluation")
    attempts = manifest["attempts"]
    if not isinstance(attempts, list) or len(attempts) > ATTEMPTS:
        raise ValueError("invalid attempt count")
    rounds = []
    for number, attempt in enumerate(attempts, 1):
        if attempt["attempt"] != number or attempt.get("error"):
            raise ValueError(f"attempt {number} has no verified result")
        directory = data / "attempts" / f"attempt-{number}"
        digest = hashlib.sha256((directory / "controller.py").read_bytes()).hexdigest()
        if digest != attempt["controller_sha256"]:
            raise ValueError(f"attempt {number} controller digest mismatch")
        final = json.loads((directory / "sim/final.json").read_text())
        result = grade(final, instance, validate_metrics)
        if result["infra_error"] or result["primary_score"] != attempt["primary_score"]:
            raise ValueError(f"attempt {number} score mismatch")
        rounds.append(result)
    if rounds:
        winner = max(range(len(rounds)), key=lambda index: rounds[index]["primary_score"])
        return {**rounds[winner], "attempts": len(rounds), "best_attempt": winner + 1}
    metric = instance["metric_spec"]["primary"]
    return {"success": 0.0, "return": 0.0, "steps": 0, "result_valid": True, "infra_error": 0,
            "reason": "no_submission", "primary_metric": metric, "primary_score": 0.0,
            "native_metrics": {metric: 0.0}, "attempts": 0}


def main():
    output = Path("/logs/verifier")
    output.mkdir(parents=True, exist_ok=True)
    try:
        result = evaluate(Path("/data"), json.loads(Path("/tests/instance.json").read_text()))
    except (OSError, ValueError, KeyError, TypeError, AssertionError) as error:
        result = {"success": 0.0, "infra_error": 1, "result_valid": False,
                  "error_category": "evidence", "error": str(error)}
    (output / "metrics.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    (output / "reward.json").write_text(json.dumps({
        key: value for key, value in result.items() if isinstance(value, (int, float))
    }, indent=2, allow_nan=False) + "\n")
    if result["infra_error"]:
        raise SystemExit("missing or inconsistent trusted attempt evidence")
    (output / "reward.txt").write_text(str(result["success"]) + "\n")


if __name__ == "__main__":
    main()
