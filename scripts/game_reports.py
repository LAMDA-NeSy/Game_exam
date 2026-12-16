#!/usr/bin/env python3
"""Derived game scores from Harbor evidence; never schedules or runs trials."""

from __future__ import annotations

import csv
import hashlib
import json
import math
import sys
import tomllib
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "game_first_exam/runtime"))
from config_schema import validate_metric_spec
from chess_policy import RESEARCH_TASKS, STRICT_POLICY
from game_runtime import (
    RUNNER_VERSION,
    frozen_instance_metadata,
    validate_report_code,
)
from reducers import resolve
from write_task_results import classify, load_json, not_a_result


def research_bridge_failure(artifacts):
    audit = artifacts / "run/chess-private/bridge-submit.jsonl"
    if not audit.is_file():
        return "missing_chess_bridge_audit"
    try:
        remaining = set()
        delivered = set()
        for line in audit.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            key = (row["request_id"], row["expected_step"] + 1, row["action"])
            if row["event"] == "transport_error":
                if key not in delivered:
                    remaining.add(key)
            elif row["event"] == "response_available":
                remaining.discard(key)
                delivered.add(key)
            else:
                return "invalid_chess_bridge_audit"
        if not remaining:
            return None
        episode = artifacts / "data/episode.jsonl"
        for line in episode.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            if row.get("event") == "step" and (row["request_id"], row["step"], row["action"]) in remaining:
                return "chess_committed_reply_unavailable"
    except (OSError, ValueError, KeyError, TypeError):
        return "invalid_chess_bridge_audit"
    return None


CHESS_BENCHMARKS = {"chess", "chess-research", "chess-v02"}
CHESS_POINTS = {"win": 100, "draw": 50, "loss": 0, "illegal_action": 0, "unfinished": 0}


def chess_evidence_matches(rewards, saved_reward, metrics, final, task_record):
    """Cross-check the independently collected verifier and simulator records."""
    native = metrics.get("native_metrics")
    if (metrics.get("result_valid") is not True or final.get("result_valid") is not True
            or not isinstance(native, dict) or native != final.get("metrics")
            or final.get("instance_sha256") != task_record["instance_sha256"]):
        return False
    fields = ("primary_score", "success", "steps", "return", "infra_error")
    if any(type(rewards.get(key)) not in (int, float)
           or saved_reward.get(key) != rewards[key] or metrics.get(key) != rewards[key]
           for key in fields):
        return False
    outcome = native.get("outcome")
    points = CHESS_POINTS.get(outcome) if isinstance(outcome, str) else None
    return (points is not None and type(native.get("match_points")) is int
            and native["match_points"] == points == rewards["primary_score"]
            and rewards["success"] == int(outcome == "win") and rewards["infra_error"] == 0
            and rewards["steps"] == final.get("steps") == native.get("agent_decisions")
            and rewards["return"] == final.get("return") and metrics.get("reason") == final.get("reason"))


def trace_matches(trace, native_metrics):
    try:
        with trace.open("rb") as stream:
            return hashlib.file_digest(stream, "sha256").hexdigest() == native_metrics.get("trace_sha256")
    except OSError:
        return False


def summarize_trial(path, snapshot=None):
    result = json.loads(path.read_text())
    rewards = (result.get("verifier_result") or {}).get("rewards") or {}
    status, reason, _ = classify(path.parent, result, rewards)
    final = load_json(path.parent / "artifacts/data/final.json") or load_json(path.parent / "verifier/final.json")
    metrics = load_json(path.parent / "verifier/metrics.json")
    error_category = metrics.get("error_category") or final.get("error_category")
    task = result.get("task_name", "").rsplit("/", 1)[-1]
    task_record = (snapshot or {}).get("tasks", {}).get(task, {})
    is_chess = task_record.get("benchmark") in CHESS_BENCHMARKS
    if is_chess and status != "not_a_result":
        # Apply the same infrastructure veto to a recorded White win as to a draw or loss.
        invalid_reason = not_a_result(path.parent, result, rewards)
        if invalid_reason:
            status, reason = "not_a_result", invalid_reason
    if (snapshot and snapshot["agent"] == "codex" and task_record.get("tool_policy") == STRICT_POLICY):
        marker = path.parent / "artifacts/run/chess-private/codex-state"
        if not marker.is_file() or marker.read_text().strip() != "ready":
            status, reason, error_category = "not_a_result", "chess_tool_sandbox_unverified", "infrastructure"
    if task_record.get("benchmark") in {"chess-research", "chess-v02"}:
        bridge_failure = research_bridge_failure(path.parent / "artifacts")
        if bridge_failure and status != "not_a_result":
            status, reason, error_category = "not_a_result", bridge_failure, "infrastructure"
    native_metrics = metrics.get("native_metrics", final.get("metrics")) or {}
    if is_chess and status != "not_a_result":
        saved_reward = load_json(path.parent / "verifier/reward.json")
        if not chess_evidence_matches(rewards, saved_reward, metrics, final, task_record):
            status, reason, error_category = "not_a_result", "chess_verifier_evidence_mismatch", "evidence"
        elif not trace_matches(path.parent / "artifacts/data/chess_plies.jsonl", native_metrics):
            status, reason, error_category = "not_a_result", "chess_collected_trace_mismatch", "evidence"
    if status == "not_a_result" and not error_category:
        error_category = "infrastructure"
    return {
        "error_category": error_category,
        "outcome_class": error_category or ("success" if status == "success" else "game_failure"),
        "model_usage": {
            k: (result.get("agent_result") or {}).get(k)
            for k in ("n_input_tokens", "n_output_tokens", "n_cache_tokens", "cost_usd")
        },
        "task": task,
        "trial": path.parent.name,
        "valid": status != "not_a_result",
        "status": status,
        "invalid_reason": reason,
        "success": rewards.get("success"),
        "steps": rewards.get("steps"),
        "return": rewards.get("return"),
        "native_metrics": native_metrics if isinstance(native_metrics, dict) else {},
        "invalid_actions": final.get("invalid_actions"),
        "terminal_reason": final.get("reason"),
        "elapsed_seconds": final.get("elapsed_seconds"),
        "resource_monitor_missing": rewards.get("resource_monitor_missing"),
        "resource_enforced": rewards.get("resource_enforced"),
        "exception": (result.get("exception_info") or {}).get("exception_type"),
        "artifacts": str(path.parent / "artifacts"),
    }


def aggregate(trials, records):
    unexpected = {row["task"] for row in trials} - records.keys()
    if unexpected:
        raise ValueError(f"trials outside frozen suite: {sorted(unexpected)}")
    groups = {}
    for name, record in records.items():
        validate_metric_spec(record["metric_spec"])
        group = groups.setdefault(
            record["benchmark"],
            {
                "expected": 0,
                "valid": 0,
                "missing": 0,
                "infra_errors": 0,
                "environment_errors": 0,
                "infrastructure_errors": 0,
                "evidence_errors": 0,
                "metric_spec": record["metric_spec"],
                "successes": 0,
                "success_label": record["metric_spec"]["success_label"],
                "primary_metric": record["metric_spec"]["primary"],
                "families": {},
                "rows": [],
            },
        )
        if group["metric_spec"] != record["metric_spec"]:
            raise ValueError("incompatible metric definitions within benchmark")
        group["expected"] += 1
        family = group["families"].setdefault(record["family"], {"expected": 0, "rows": []})
        family["expected"] += 1
        matches = [row for row in trials if row["task"] == name]
        if not matches:
            group["missing"] += 1
            continue
        if len(matches) != 1:
            raise ValueError(f"multiple attempts for {name}; void infrastructure attempts explicitly first")
        row = matches[0]
        row.update({k: record[k] for k in ("benchmark", "family", "seed", "digest")})
        row["primary_metric"] = group["primary_metric"]
        row["primary_score"] = row["native_metrics"].get(group["primary_metric"]) if row["valid"] else None
        if not row["valid"]:
            group["infra_errors"] += 1
            category = row.get("error_category") or "infrastructure"
            group[
                {"environment": "environment_errors", "evidence": "evidence_errors"}.get(
                    category, "infrastructure_errors"
                )
            ] += 1
            continue
        if type(row["primary_score"]) not in (int, float) or not math.isfinite(row["primary_score"]):
            raise ValueError(f"missing or nonfinite primary score in valid trial: {name}")
        if record["benchmark"] in CHESS_BENCHMARKS and row["primary_score"] not in (0, 50, 100):
            raise ValueError(f"invalid Chess primary score: {name}")
        group["valid"] += 1
        group["successes"] += int(row["success"] == 1)
        group["rows"].append(row)
        family["rows"].append(row)
    for benchmark, group in groups.items():
        rows = group.pop("rows")
        if benchmark in CHESS_BENCHMARKS:
            outcomes = dict.fromkeys(("win", "draw", "loss", "illegal_action", "unfinished", "unknown"), 0)
            legal_counts = []
            for row in rows:
                outcome = row["native_metrics"].get("outcome")
                if not isinstance(outcome, str) or outcome not in outcomes:
                    outcome = "unknown"
                outcomes[outcome] += 1
                legal_plies = row["native_metrics"].get("agent_legal_plies")
                decisions = row["native_metrics"].get("agent_decisions")
                if type(legal_plies) is int and type(decisions) is int and 0 <= legal_plies <= decisions:
                    legal_counts.append(legal_plies)
            group["chess_diagnostics"] = {
                "version": "chess-diagnostics/1.0.0",
                "outcomes": outcomes,
                "legal_plies_observed": len(legal_counts),
                "at_least_one_legal_white_ply": sum(count >= 1 for count in legal_counts),
                "at_least_two_legal_white_plies": sum(count >= 2 for count in legal_counts),
            }
        group["complete"] = group["valid"] == group["expected"]
        group["mean_primary_score"] = mean(row["primary_score"] for row in rows) if rows else None
        group["success_rate"] = group["successes"] / group["valid"] if rows else None
        group["mean_steps"] = mean(row["steps"] for row in rows) if rows else None
        observed = []
        for family in group["families"].values():
            selected = family.pop("rows")
            family["valid"] = len(selected)
            family["successes"] = sum(row["success"] == 1 for row in selected)
            family["mean_primary_score"] = mean(row["primary_score"] for row in selected) if selected else None
            if selected:
                observed.append(family["mean_primary_score"])
        suite_complete = group["complete"]
        if benchmark == "chess-research":
            planned = {name for name, record in records.items() if record["benchmark"] == benchmark}
            group["full_research_suite_planned"] = planned == RESEARCH_TASKS
            suite_complete = suite_complete and group["full_research_suite_planned"]
            group["full_research_suite_complete"] = suite_complete
        group["macro_primary_score"] = mean(observed) if suite_complete else None
        group["observed_macro_primary_score"] = mean(observed) if observed else None
        spec = group["metric_spec"]
        extra = resolve(spec["reducer"], spec["reducer_version"])(rows, suite_complete)
        if extra.keys() & group.keys():
            raise ValueError("reducer cannot overwrite common completeness/accounting fields")
        group.update(extra)
    valid = sum(group["valid"] for group in groups.values())
    return {
        "benchmarks": groups,
        "expected_trials": len(records),
        "valid_trials": valid,
        "complete": valid == len(records),
    }


def write_report(job, snapshot, output=None, configuration_link="suite-snapshot.json"):
    validate_report_code(snapshot)
    output_dir = Path(output) if output is not None else job
    output_dir.mkdir(parents=True, exist_ok=True)
    trials = [summarize_trial(path, snapshot) for path in sorted(job.glob("*/result.json"))]
    summary = {
        **snapshot,
        "report_runner_version": RUNNER_VERSION,
        "trials": trials,
        **aggregate(trials, snapshot["tasks"]),
    }
    (output_dir / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")
    fields = [
        "task",
        "benchmark",
        "family",
        "seed",
        "valid",
        "status",
        "invalid_reason",
        "success",
        "primary_metric",
        "primary_score",
        "return",
        "steps",
        "terminal_reason",
        "elapsed_seconds",
        "resource_monitor_missing",
        "resource_enforced",
        "invalid_actions",
        "error_category",
        "outcome_class",
        "digest",
        "trial",
    ]
    with (output_dir / "episodes.csv").open("w", newline="") as output:
        writer = csv.DictWriter(output, fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(trials)
    fmt = lambda value: "—" if value is None else f"{value:.4f}"
    lines = [
        "# Game evaluation",
        "",
        f"Job: {snapshot['suite']}; agent: {snapshot['agent']}; model: {snapshot['model']}.",
        "",
        f"Valid episodes: {summary['valid_trials']}/{summary['expected_trials']}; complete: {summary['complete']}.",
        "",
        "| Benchmark | Valid / planned | Primary metric | Observed mean | Complete family macro | Success definition | Successes |",
        "| --- | ---: | --- | ---: | ---: | --- | ---: |",
    ]
    notes = []
    for benchmark, group in summary["benchmarks"].items():
        lines.append(
            f"| {benchmark} | {group['valid']}/{group['expected']} | {group['primary_metric']} | "
            f"{fmt(group['mean_primary_score'])} | {fmt(group['macro_primary_score'])} | "
            f"{group['success_label']} | {group['successes']}/{group['valid']} |"
        )
        if "chess_diagnostics" in group:
            if group.get("full_research_suite_planned") is False:
                notes += ["", "Chess Research selected a subset of the six frozen tasks; only observed means are reported."]
            counts = group["chess_diagnostics"]["outcomes"]
            notes += [
                "",
                f"{benchmark} verified outcomes (valid episodes): {counts['win']} wins, "
                f"{counts['draw']} draws, {counts['loss']} losses, "
                f"{counts['illegal_action']} illegal-action endings, {counts['unfinished']} unfinished, "
                f"{counts['unknown']} unknown.",
                "",
            ]
        if "crafter_score" in group:
            notes += [
                "",
                f"Crafter achievement score: {fmt(group['crafter_score'])} (0–100); individual achievement rates in summary.json.",
                "",
            ]
    lines += notes
    lines += [
        "",
        "No cross-benchmark score is computed. A Crafter milestone failure is still a valid achievement score.",
        "One fresh session per frozen instance; no automatic retries. Valid failures remain counted.",
        "Environment faults, infrastructure failures and invalid evidence are separate invalid outcomes, not model failures.",
        "Live grading trusts the isolated simulator and collection boundary. Privileged grading independently replays the submitted actions in the verifier.",
        "Partial observed means are labelled; complete macro scores require every planned episode to be valid.",
        "",
        f"[Episode CSV](episodes.csv) · [Full summary and evidence paths](summary.json) · [Harbor run lock]({configuration_link})",
    ]
    (output_dir / "REPORT.md").write_text("\n".join(lines) + "\n")
    return summary


def write_harbor_report(job):
    """Read task identity and run settings from Harbor's lock, not a second run snapshot."""
    from harbor.publisher.packager import Packager
    from config_schema import validate_instance
    from game_schemas import register_schemas
    from task_conventions import task_dir

    job = Path(job).resolve()
    provenance = json.loads((job / "game-provenance.json").read_text())
    validate_report_code(provenance)
    lock = json.loads((job / "lock.json").read_text())
    config = json.loads((job / "config.json").read_text())
    register_schemas()
    records = {}
    planned_trials = {}
    agents = set()
    for trial in lock["trials"]:
        task = trial["task"]
        if task["type"] != "local" or not task.get("path"):
            raise ValueError("game summary requires retained local task copies")
        name = task["name"]
        if name in records:
            raise ValueError("game summary requires one attempt and one agent per task")
        path = Path(task["path"])
        actual, _ = Packager.compute_content_hash(path)
        if "sha256:" + actual != task["digest"]:
            raise ValueError(f"{name}: task contents differ from Harbor lock")
        instance = json.loads((path / "tests/instance.json").read_text())
        validate_instance(instance)
        records[name] = {k: instance[k] for k in ("benchmark", "family", "seed", "metric_spec")}
        if "tool_policy" in instance:
            records[name]["tool_policy"] = instance["tool_policy"]
        if instance["benchmark"] in CHESS_BENCHMARKS:
            canonical_digest = (task_dir(name) / "DIGEST").read_text().strip()
            if canonical_digest != task["digest"]:
                raise ValueError(f"{name}: task digest differs from frozen Chess candidate")
            records[name]["instance_sha256"] = frozen_instance_metadata(instance)["instance_sha256"]
        records[name]["digest"] = task["digest"]
        config_task = tomllib.loads((path / "task.toml").read_text(encoding="utf-8")).get("task")
        planned_trials[name] = (trial, config_task["name"] if config_task is not None else name)
        agents.add((trial["agent"].get("name"), trial["agent"].get("model_name")))
    if not records or len(agents) != 1:
        raise ValueError("game summary requires a nonempty single-agent job")
    # Result locks must belong to the same planned task contents; rejected attempts
    # cannot silently replace a task or improve the denominator.
    for result in job.glob("*/result.json"):
        trial_lock = json.loads((result.parent / "lock.json").read_text())
        task = trial_lock["task"]
        if task["name"] not in records or task["digest"] != records[task["name"]]["digest"]:
            raise ValueError("trial task differs from Harbor job lock")
        planned_lock, task_name = planned_trials[task["name"]]
        if trial_lock["agent"] != planned_lock["agent"]:
            raise ValueError("trial agent configuration differs from Harbor job lock")
        if trial_lock != planned_lock:
            raise ValueError("trial configuration differs from Harbor job lock")
        native_result = json.loads(result.read_text())
        if (native_result.get("task_name") != task_name
                or (native_result.get("task_id") or {}).get("path") != task["path"]):
            raise ValueError("result task differs from Harbor trial lock")
        if native_result.get("trial_name") != result.parent.name:
            raise ValueError("result trial name differs from its directory")
    agent, model = next(iter(agents))
    context = {
        "suite": config["job_name"],
        "agent": agent,
        "model": model,
        "tasks": records,
        "report_code_sha256": provenance["report_code_sha256"],
        "configuration_source": "../config.json",
        "lock_source": "../lock.json",
    }
    return write_report(job, context, output=job / "game-report", configuration_link="../lock.json")


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path)
    args = parser.parse_args()
    summary = write_harbor_report(args.job)
    print(json.dumps(summary["benchmarks"], indent=2))
    return 0 if summary["complete"] else 1


if __name__ == "__main__":
    sys.exit(main())
