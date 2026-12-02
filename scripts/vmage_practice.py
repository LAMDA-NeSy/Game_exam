#!/usr/bin/env python3
"""Run V-MAGE's ranked standard tasks and isolated practice-to-test stages."""
import argparse
import json
import math
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tomllib

import files_image
import stamp_mtimes
import task_conventions as tc
from prepare_games import load_suite

ROOT = Path(__file__).resolve().parents[1]
CODE = ROOT / "game_first_exam/benchmarks/vmage/common"
PLAN = ROOT / "configs/vmage-practice.toml"
SAFE_SUFFIXES = {".py", ".md", ".txt", ".json"}


def read_json(path):
    return json.loads(path.read_text())


def write_json(path, value):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")
    tmp.replace(path)


def task_name(game, level):
    return f"vmage-{game}-{level}-i01-standard"


def evaluation_plan():
    plan = tomllib.loads(PLAN.read_text())
    suite, standard = load_suite("vmage-ranked")
    _, default = load_suite("vmage")
    _, extra = load_suite("vmage-extra")
    frozen = default | extra
    expected = set()
    if not 0 < plan["standard_share"] < 1 or not 0 < plan["anchor_score"] < 1:
        raise ValueError("invalid mode share or anchor score")
    for game, stages in plan["games"].items():
        practice = set(stages["practice"])
        formal = set(stages["formal"])
        weights = stages["standard"]
        if (not practice or not formal or practice & formal or not formal <= weights.keys()
                or len(practice) != len(stages["practice"]) or len(formal) != len(stages["formal"])
                or sum(weights.values()) != 100 or any(type(w) is not int or w <= 0 for w in weights.values())):
            raise ValueError(f"invalid practice plan for {game}")
        if game == "race":
            wins = stages["reference_wins"]
            if wins.keys() != weights.keys() or any(
                type(w) is not int or not 0 <= w <= plan["reference_trials"] for w in wins.values()
            ):
                raise ValueError("invalid Race calibration counts")
        else:
            anchors = stages["anchors"]
            if anchors.keys() != weights.keys() or any(
                type(a) not in (int, float) or not math.isfinite(a) or a <= 0 for a in anchors.values()
            ):
                raise ValueError(f"invalid score anchors for {game}")
        expected.update(task_name(game, level) for level in weights)
        for level in set(weights) | practice:
            name = task_name(game, level)
            if name not in frozen or frozen[name][1]["agent"]["timeout_sec"] != plan["formal_seconds"]:
                raise ValueError(f"missing or incompatible frozen task: {name}")
    if expected != standard.keys():
        raise ValueError("ranked suite and evaluation configuration disagree")
    return plan, suite, frozen


def restore_strategy(output, destination):
    """Copy the regular, small source/text files from the collected strategy folder."""
    destination.mkdir()
    sources = output / "strategy"
    if not output.is_symlink() and not sources.is_symlink() and sources.is_dir():
        candidates = sorted(sources.iterdir())
        if len(candidates) > 64:
            raise ValueError("too many practice deliverables")
    else:
        candidates = []
    total = 0
    for source in candidates:
        mode = source.lstat()
        if not stat.S_ISREG(mode.st_mode) or source.suffix not in SAFE_SUFFIXES:
            continue
        if re.fullmatch(r"[A-Za-z0-9_.-]{1,96}", source.name) is None:
            continue
        total += mode.st_size
        if total > 512 * 1024:
            raise ValueError("practice deliverables exceed 512 KiB")
        shutil.copyfile(source, destination / source.name)
    return [path.name for path in sorted(destination.iterdir())]


def add_model_catalog(task, catalog):
    shutil.copyfile(catalog, task / "environment/codex-model-catalog.json")
    with (task / "environment/Dockerfile").open("a") as image:
        image.write("\nCOPY codex-model-catalog.json /opt/codex-model-catalog.json\n")


def stage_task(source, destination, catalog=None):
    shutil.copytree(source, destination)
    if catalog is not None:
        add_model_catalog(destination, catalog)
    return destination


def finalize_task(task):
    (task / "DIGEST").write_text(tc.digest(task) + "\n")
    stamp_mtimes.stamp_tree(str(task), full=True)
    return task


PRACTICE_INSTRUCTION = """# V-MAGE {game} practice

Use the public screenshots to develop a controller for subsequent scored levels.
The practice pool is {levels}. You have {seconds} seconds of wall time for all
practice, including thinking, writing code and game execution. You may start as
many episodes as time allows. start(level) closes the previous episode and gives
you its score and reason. Use only the public practice client.

```python
from practice_client import PracticeClient
game = PracticeClient()
print(game.spec())
episode = game.start("{first}")
print(episode["spec"]["action_schema"]["enum"])
obs = game.observe(episode["episode"])
game.save_image(obs, "/app/output/view.png")
# obs = game.step(episode["episode"], action, expected_step=obs["step"])
```

Save reusable Python code and notes directly in /app/output/strategy/.
Use at most 64 entries and 512 KiB of regular .py, .txt, .md, or .json files.
Each scored task receives an independent copy of those files and starts fresh.
Consult general tools or docs only. Do not look up a particular task's solution,
oracle, hidden state, or replay.

## Game rules
{rules}
"""

PRACTICE_VERIFY = """python3 - <<'PYVERIFY'
import json
from pathlib import Path
record = json.loads(Path('/data/practice.json').read_text())
if not record['result_valid']:
    raise SystemExit('practice simulator error')
Path('/logs/verifier/reward.json').write_text(json.dumps({'result_valid': 1}))
PYVERIFY
"""

def make_practice(game, levels, frozen, task, catalog, seconds):
    first = frozen[task_name(game, levels[0])][0]
    stage_task(first, task, catalog)
    environment = task / "environment"
    sim = environment / "sim"
    shutil.copyfile(CODE / "practice_service.py", sim / "practice_service.py")
    shutil.copyfile(CODE / "practice_client.py", environment / "practice_client.py")
    bindings = {}
    rules = []
    for level in levels:
        source = frozen[task_name(game, level)][0]
        name = level + ".json"
        shutil.copyfile(source / "environment/sim/instance.json", sim / name)
        bindings[level] = f"/srv/{name}"
        instruction = (source / "instruction.md").read_text()
        actions = instruction.split("### Actions and feedback\n", 1)[1].strip().split("\n\n", 1)[0]
        rule_section = instruction.split("## Rules\n", 1)[1].split("## Client", 1)[0]
        rule_section = re.sub(r"(?m)^- \*\*(?:One episode|Drive the game with a program)\.\*\* .*\n",
                              "", rule_section)
        rules.append(f"### {level}\n\n{rule_section.strip()}\n\n{actions}")
    write_json(sim / "practice_levels.json", bindings)
    with (sim / "Dockerfile").open("a") as image:
        instances = " ".join(f"{level}.json" for level in bindings)
        image.write(f"\nCOPY practice_service.py practice_levels.json {instances} /srv/\n")
    with (environment / "Dockerfile").open("a") as image:
        image.write("\nCOPY practice_client.py /app/practice_client.py\n")
    compose = environment / "docker-compose.yaml"
    compose.write_text(compose.read_text().replace("python3 /srv/server.py", "python3 /srv/practice_service.py"))
    task_toml = task / "task.toml"
    text = re.sub(r"(?ms)^artifacts = \[.*?^\]", '''artifacts = [
  { source = "/var/rcb-monitor/", service = "rcb_monitor" },
  { source = "/data/practice.json", service = "sim" },
  "/app/output/",
]''', task_toml.read_text(), count=1)
    if tomllib.loads(text)["agent"]["timeout_sec"] != seconds:
        raise ValueError("practice offer and Harbor agent timeout disagree")
    text = text.replace("/data/final.json", "/data/practice.json")
    text = text.replace(task_name(game, levels[0]), task.name)
    task_toml.write_text(text)
    (task / "instruction.md").write_text(PRACTICE_INSTRUCTION.format(
        game=game, levels=", ".join(levels), seconds=seconds, first=levels[0], rules="\n\n".join(rules),
    ))
    verifier = task / "tests/test.sh"
    verify_text = verifier.read_text()
    trusted_grader = "python3 /tests/grade.py 2>/logs/verifier/grade.log"
    if verify_text.count(trusted_grader) != 1:
        raise ValueError("unexpected frozen verifier")
    verifier.write_text(verify_text.replace(trusted_grader, PRACTICE_VERIFY))
    shutil.rmtree(task / "solution")
    return finalize_task(task)


def append_strategy(task, strategy, files):
    destination = task / "environment/practice_strategy"
    shutil.copytree(strategy, destination)
    if not files:
        (destination / "empty.txt").write_text("No strategy files were saved during practice.\n")
    with (task / "environment/Dockerfile").open("a") as image:
        image.write("\nCOPY practice_strategy/ /app/practice_strategy/\n")
    instruction = task / "instruction.md"
    text = instruction.read_text()
    note = "\n## Prior practice\n\nYour own practice code and notes, if saved, are in /app/practice_strategy/. You may adapt them. Play this new episode with the standard client.\n"
    instruction.write_text(text.replace("\n## External material", note + "\n## External material", 1))


def run_trials(out, name, entries, profile, concurrency, env, live):
    config = out / f"{name}.json"
    write_json(config, {"tasks": entries, "n_attempts": 1, "retry": {"max_retries": 0}})
    job = out / "jobs" / name
    cmd = ["harbor", "run", "-c", str(profile), "-c", str(config), "-n", str(concurrency),
           "--jobs-dir", str(job.parent), "--job-name", name, "-y"]
    if live:
        cmd.extend(["--plugin", "game_harbor:GameRecords"])
    print(f"Starting {name}: {len(entries)} trial(s)", flush=True)
    with (out / f"{name}.log").open("w") as log:
        subprocess.run(cmd, cwd=ROOT, env=env, stdin=subprocess.DEVNULL, stdout=log,
                       stderr=subprocess.STDOUT, check=True)
    results = {}
    for record in sorted(job.glob("*/result.json")):
        result = read_json(record)
        task_id = result["task_name"].rsplit("/", 1)[-1]
        if task_id in results:
            raise ValueError(f"duplicate attempt: {task_id}")
        agent = result.get("agent_info") or {}
        failure = (result.get("exception_info") or {}).get("exception_type")
        if failure not in (None, "AgentTimeoutError"):
            raise ValueError(f"{name}: {task_id} failed with {failure}")
        if agent.get("name") == "codex" and not (result.get("agent_result") or {}).get("n_input_tokens"):
            raise ValueError(f"{name}: {task_id} lacks model usage")
        results[task_id] = record.parent
    expected = {Path(item["path"]).name for item in entries}
    if results.keys() != expected:
        raise ValueError(f"{name}: missing results: {expected - results.keys()}")
    return results


def raw_rows(trials):
    rows = []
    for name, trial in trials.items():
        reward = read_json(trial / "verifier/reward.json")
        if (not reward.get("result_valid") or any(reward.get(k) for k in
                ("infra_error", "sim_error", "environment_error"))):
            raise ValueError(f"invalid verifier result: {name}")
        score = reward["primary_score"]
        if type(score) not in (int, float) or not math.isfinite(score):
            raise ValueError(f"invalid raw score: {name}")
        final = read_json(trial / "artifacts/data/final.json")
        if score != final["metrics"]["native_score"]:
            raise ValueError(f"raw score and sealed simulator record disagree: {name}")
        video = trial / "artifacts/data/replay.mp4"
        rows.append({"task": name, "raw_score": score, "steps": final["steps"],
                     "reason": final["reason"], "video": str(video) if video.is_file() else None})
    return rows


def score_mode(plan, rows, level_group):
    groups = {}
    level_scores = {}
    expected = {task_name(game, level) for game, stages in plan["games"].items() for level in stages[level_group]}
    if rows.keys() != expected:
        raise ValueError(f"incomplete or unexpected {level_group} results")
    for game, stages in plan["games"].items():
        levels = stages[level_group]
        weights = stages["standard"]
        for level in levels:
            name = task_name(game, level)
            raw = rows[name]
            if game == "race":
                if raw not in (0, 100):
                    raise ValueError(f"invalid Race score for {name}")
                score = raw / 100
            else:
                score = min(1, max(0, plan["anchor_score"] * raw / stages["anchors"][level]))
            level_scores[name] = score
        groups[game] = (sum(weights[level] * level_scores[task_name(game, level)] for level in levels)
                        / sum(weights[level] for level in levels))
    return {"levels": level_scores, "games": groups, "score": sum(groups.values()) / len(groups)}


def score_summary(plan, standard, formal):
    """Normalize verifier scores and aggregate complete evaluation modes."""
    raw = {row["task"]: row["raw_score"] for row in standard}
    after = {row["task"]: row["raw_score"] for row in formal}
    ranked = {}
    if standard:
        ranked["standard"] = score_mode(plan, raw, "standard")
    if formal:
        ranked["practice_to_test"] = score_mode(plan, after, "formal")
    if standard and formal:
        share = plan["standard_share"]
        before_score = ranked["standard"]["score"]
        after_score = ranked["practice_to_test"]["score"]
        baseline = score_mode(plan, {name: raw[name] for name in after}, "formal")
        ranked["overall"] = share * before_score + (1 - share) * after_score
        ranked["matched_standard"] = baseline
        ranked["matched_delta"] = after_score - baseline["score"]
    return ranked


def save_report(out, plan, summary):
    write_json(out / "results.json", {**summary, "scores": score_summary(plan, summary["standard"], summary["formal"])})


def run_standard(out, games, frozen, catalog, profile, concurrency, env):
    entries = []
    for game, stages in games.items():
        for level in stages["standard"]:
            name = task_name(game, level)
            task = stage_task(frozen[name][0], out / "standard" / name, catalog)
            entries.append({"path": str(finalize_task(task)), "source": f"vmage_{game}"})
    return raw_rows(run_trials(out, "standard", entries, profile, concurrency, env, True))


def run_practice(out, plan, frozen, catalog, profile, concurrency, env):
    games = plan["games"]
    entries = []
    for game, stages in games.items():
        task = out / "practice" / f"vmage-{game}-practice"
        make_practice(game, stages["practice"], frozen, task, catalog, plan["practice_seconds"])
        entries.append({"path": str(task), "source": f"vmage_{game}"})
    training = run_trials(out, "practice", entries, profile, concurrency, env, False)
    formal = []
    practice = {}
    for game, stages in games.items():
        trial = training[f"vmage-{game}-practice"]
        record = read_json(trial / "artifacts/data/practice.json")
        verification = read_json(trial / "verifier/reward.json")
        if not record["result_valid"] or not verification.get("result_valid"):
            raise ValueError(f"{game}: invalid practice evidence")
        strategy = out / "strategy" / game
        strategy.parent.mkdir(exist_ok=True)
        files = restore_strategy(trial / "artifacts/app/output", strategy)
        for level in stages["formal"]:
            name = task_name(game, level)
            task = stage_task(frozen[name][0], out / "formal" / name, catalog)
            append_strategy(task, strategy, files)
            formal.append({"path": str(finalize_task(task)), "source": f"vmage_{game}"})
        practice[game] = {"episodes": record["episodes"], "transferred": files}
    return practice, raw_rows(run_trials(out, "formal", formal, profile, concurrency, env, True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--profile", type=Path, required=True, help="Harbor agent profile JSON")
    parser.add_argument("--mode", choices=("standard", "practice", "both"), default="both")
    parser.add_argument("--concurrency", type=int, default=2)
    parser.add_argument("--catalog", type=Path, help="Optional Codex model capability catalog JSON")
    args = parser.parse_args()
    if args.concurrency < 1:
        parser.error("concurrency must be positive")
    out = args.output.resolve()
    profile = args.profile.resolve()
    profile_data = read_json(profile)
    agents = profile_data.get("agents", [])
    if len(agents) != 1 or profile_data.get("tasks") or profile_data.get("datasets"):
        parser.error("profile must specify exactly one agent and no tasks or datasets")
    if args.catalog is not None and agents[0].get("name") != "codex":
        parser.error("--catalog requires a Codex profile")
    plan, suite, frozen = evaluation_plan()
    out.mkdir(parents=True, mode=0o700)
    write_json(out / "evaluation-plan.json", plan)
    if args.catalog is not None:
        agents[0].setdefault("kwargs", {}).setdefault("config", {})["model_catalog_json"] = "/opt/codex-model-catalog.json"
        profile = out / "agent-profile.json"
        write_json(profile, profile_data)
    env = dict(os.environ, EFE_ROOT=str(ROOT), PYTHONPATH=str(ROOT / "scripts"),
               PYTHONDONTWRITEBYTECODE="1")
    for name in suite["files_images"]:
        files_image.build(name)
    summary = {"version": plan["version"], "standard": [], "practice": {}, "formal": []}
    if args.mode in ("standard", "both"):
        summary["standard"] = run_standard(out, plan["games"], frozen, args.catalog, profile, args.concurrency, env)
        save_report(out, plan, summary)
    if args.mode in ("practice", "both"):
        summary["practice"], summary["formal"] = run_practice(
            out, plan, frozen, args.catalog, profile, args.concurrency, env,
        )
        save_report(out, plan, summary)
    print(out / "results.json")


if __name__ == "__main__":
    main()
