"""Recompute one complete fixed-panel Mini Metro score per native Harbor job."""
import argparse
import csv
import json
import sys
from pathlib import Path

from game_reports import ROOT, write_harbor_report
from grade import grade
from prepare_games import load_suite

sys.path.append(str(ROOT / "game_first_exam/benchmarks/minimetro"))
from metric_rules import validate_metrics

MAPS = ("classic", "river", "delta", "lake")


def panel():
    _, plans = load_suite("minimetro")
    expected = {(m, seed) for m in MAPS for seed in range(10)}
    if len(plans) != 40 or {(i["family"], i["seed"]) for _, _, i in plans.values()} != expected:
        raise ValueError("expected seeds 0..9 on all four maps")
    return {name: ((task / "DIGEST").read_text().strip(), instance)
            for name, (task, _, instance) in plans.items()}


def original_budget(config, agent):
    return (config.get("timeout_multiplier", 1) == 1
            and config.get("agent_timeout_multiplier") in (None, 1)
            and not agent.get("resume_trajectory")
            and all(agent.get(key) is None for key in
                    ("override_timeout_sec", "max_timeout_sec", "load_trajectory")))


def score(job, plans):
    provenance = json.loads((job / "game-provenance.json").read_text())
    if provenance["status"] != "complete":
        raise ValueError(f"{job}: incomplete GameRecords job")
    config = json.loads((job / "config.json").read_text())
    # Harbor 0.23 omits default values in config.json, including the oracle agent.
    agents = config.get("agents", [{"name": "oracle"}])
    job_lock = json.loads((job / "lock.json").read_text())
    if (config.get("n_attempts", 1) != 1 or config.get("retry", {}).get("max_retries", 0) != 0
            or job_lock["retry"]["max_retries"] != 0
            or len(agents) != 1 or not original_budget(config, agents[0])):
        raise ValueError("expected one fresh attempt at the frozen time budget")
    report = write_harbor_report(job)
    agent = agents[0]
    if (agent.get("name", "oracle"), agent.get("model_name")) != (report["agent"], report["model"]):
        raise ValueError("agent or model differs from job lock")
    trials = report["trials"]
    if not report["complete"] or len(trials) != 40 or {t["task"] for t in trials} != plans.keys():
        raise ValueError(f"{job}: require exactly one valid result per map and seed")
    totals = dict.fromkeys(MAPS, 0)
    ends = dict.fromkeys(("native_terminated", "native_truncated", "agent_finished", "time_limit"), 0)
    for trial in trials:
        digest, instance = plans[trial["task"]]
        if (not trial["valid"] or trial["digest"] != digest
                or trial.get("exception") not in (None, "AgentTimeoutError")):
            raise ValueError(f"{trial['task']}: invalid or changed task")
        path = job / trial["trial"]
        lock = json.loads((path / "lock.json").read_text())
        if (not original_budget(lock, lock["agent"]) or lock.get("source_trial")
                or lock["task"]["name"] != trial["task"] or lock["task"]["digest"] != digest
                or lock["agent"].get("name") != report["agent"]
                or lock["agent"].get("model_name") != report["model"]):
            raise ValueError("trial identity differs from job")
        final = path / "artifacts/data/final.json"
        if not final.exists():
            final = path / "verifier/final.json"
        evidence = grade(json.loads(final.read_text()), instance, validate_metrics)
        rewards = json.loads((path / "verifier/reward.json").read_text())
        if (not evidence["result_valid"] or not rewards.get("result_valid")
                or trial["primary_score"] != evidence["primary_score"]
                or any(rewards.get(key) != evidence[key] for key in ("primary_score", "return", "steps", "success"))
                or any(trial[key] != evidence[key] for key in ("return", "steps", "success"))):
            raise ValueError(f"{trial['task']}: grade differs from sealed evidence")
        totals[instance["family"]] += evidence["primary_score"]
        ends[evidence["reason"]] += 1
    return {"agent": report["agent"], "model": report["model"], "job": job.name,
            "mean_deliveries": sum(totals.values()) / 40,
            **{m: totals[m] / 10 for m in MAPS}, **ends}


def rank(rows):
    if len({(r["agent"], r["model"]) for r in rows}) != len(rows):
        raise ValueError("duplicate agent/model jobs")
    for metric in ("mean_deliveries", *MAPS):
        values = sorted((row[metric] for row in rows), reverse=True)
        key = "rank" if metric == "mean_deliveries" else metric + "_rank"
        for row in rows:
            row[key] = 1 + values.index(row[metric])
    return sorted(rows, key=lambda r: (r["rank"], r["agent"], r["model"] or ""))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("jobs", type=Path, nargs="+")
    parser.add_argument("--csv", type=Path, help="create a new CSV alongside JSON on stdout")
    args = parser.parse_args()
    plans = panel()
    rows = rank([score(job.resolve(), plans) for job in args.jobs])
    if args.csv:
        with args.csv.open("x", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=["rank", *[k for k in rows[0] if k != "rank"]])
            writer.writeheader()
            writer.writerows(rows)
    print(json.dumps(rows, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
