"""Pair two independent Conquest trials and validate the replay-backed scores."""
import gzip
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
TASKS = ROOT / "game_first_exam/tasks/conquest"
sys.path.insert(0, str(ROOT / "game_first_exam/benchmarks/conquest"))
from instance_schema import PROGRAM, EVENTS
from metric_rules import schedule, score, validate_clock


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def stage(trials, entries, task_dir):
    require(set(trials) == {"A", "B"}, "exactly two agents A and B required")
    entries.mkdir()
    audit = {}
    for name, trial in trials.items():
        lock = read(trial / "lock.json")
        task = lock["task"]
        agent = lock["agent"]
        result = read(trial / "result.json")
        verifier = trial / "verifier"
        event = read(verifier / "event.json")
        metrics = read(verifier / "metrics.json")
        require(task["name"] == task_dir.name and task["digest"] == (task_dir / "DIGEST").read_text().strip()
                and lock["timeout_multiplier"] == 1 and lock.get("agent_timeout_multiplier", 1) in (None, 1)
                and not agent.get("override_timeout_sec")
                and not agent.get("max_timeout_sec"), "different task or budget")
        require(event["trial"] == trial.name and event["protocol"] == PROGRAM
                and event["instance_sha256"] == sha(task_dir / "tests/instance.json")
                and event["development_s"] == 1800 and event["family"] in EVENTS
                and event["clock"]["trial"] == trial.name, "inconsistent event")
        rewards = result["verifier_result"]["rewards"]
        require(metrics["result_valid"] and not rewards.get("infra_error") and not rewards.get("grader_error")
                and not metrics["infra_error"]
                and metrics["native_metrics"]["submission_present"] == int(event["status"] == "complete")
                and event["status"] in ("complete", "no_entry"), "invalid trial")
        require(event["trial"] not in {v["trial"] for v in audit.values()}, "duplicate trial")
        validate_clock(event["clock"], event["practice_used"])
        model = agent.get("model_name") or agent.get("name") or agent["import_path"]
        target = entries / name
        target.mkdir()
        (target / "event.json").write_bytes((verifier / "event.json").read_bytes())
        if event["status"] == "complete":
            bot = verifier / "frozen-bot.js"
            require(not bot.is_symlink() and bot.is_file() and bot.stat().st_size <= 262144
                    and sha(bot) == event["source_sha256"], "invalid frozen file")
            (target / "frozen-bot.js").write_bytes(bot.read_bytes())
        audit[name] = dict(trial=trial.name, model=model, task_digest=task["digest"],
                           lock_sha256=sha(trial / "lock.json"), event_sha256=sha(target / "event.json"),
                           source_sha256=event["source_sha256"], status=event["status"])
    (entries.parent / "audit.json").write_text(json.dumps(audit, indent=2))


def verify(directory):
    out = directory / "report"
    audit = read(directory / "audit.json")
    report = read(out / "report.json")
    require(set(audit) == {"A", "B"}, "two seats required")
    hashes = {}
    families, trials, instances, tasks = set(), set(), set(), set()
    for name, record in audit.items():
        entry = directory / "entries" / name
        event = read(entry / "event.json")
        require(sha(entry / "event.json") == record["event_sha256"], "event changed")
        require(all(event[k] == record[k] for k in ("trial", "source_sha256", "status"))
                and event["clock"]["trial"] == event["trial"] and event["protocol"] == PROGRAM
                and event["status"] in ("complete", "no_entry"), "inconsistent event")
        validate_clock(event["clock"], event["practice_used"])
        families.add(event["family"])
        trials.add(event["trial"])
        instances.add(event["instance_sha256"])
        tasks.add(record["task_digest"])
        if record["status"] == "complete":
            hashes[name] = sha(entry / "frozen-bot.js")
            require(hashes[name] == record["source_sha256"], "mismatched code")
    require(len(families) == len(instances) == len(tasks) == 1 and len(trials) == 2, "incompatible trials")
    family = families.pop()
    require(family in EVENTS, "unknown event")
    if len(hashes) != 2:
        require(report == dict(status="missing_submission", missing=sorted({"A","B"} - hashes.keys())),
                "unexpected result")
        return
    plan = schedule(["A", "B"], EVENTS[family])
    require(read(out / "schedule.json") == dict(games=plan, hashes=hashes), "schedule changed")
    for slot, row in zip(plan, report["games"], strict=True):
        stem = "game-%04d" % slot["id"]
        require(all(slot[k] == row[k] for k in slot) and read(out / (stem+".json")) == row
                and row["hashes"] == [hashes[k] for k in slot["players"]]
                and row["replay"] == stem + ".log.gz"
                and sha(out / row["replay"]) == row["replay_sha256"], "bad game record")
        lines = gzip.decompress((out / row["replay"]).read_bytes()).decode().splitlines()
        end = lines[lines.index("---// GAME ENDED //---") + 1].split(";")
        require(lines[0].split(";")[9] == str(slot["seed"]) and
                end == list(map(str, [row["raw_winner"], row["regions"][0], row["armies"][0],
                                    row["regions"][1], row["armies"][1], row["rounds"]])),
                "log disagrees with game record")
    require(report == dict(status="complete", games=report["games"], **score(["A","B"], report["games"])),
            "inconsistent match scores")


def run(directory, trials):
    require(set(trials) == {"A", "B"}, "two trials required")
    family = read(trials["A"] / "verifier/event.json")["family"]
    require(family in EVENTS, "unknown event")
    task_dir = TASKS / f"conquest-{family}-i01-standard"
    import files_image
    from game_preflight import validate_task
    validate_task(dict(name=task_dir.name, benchmark="conquest", family=family))
    directory.mkdir(parents=True)
    entries = directory / "entries"
    stage(trials, entries, task_dir)
    out = directory / "report"
    out.mkdir()
    files_image.build("conquest-files")
    result = subprocess.check_output(["docker", "build", "--quiet", str(task_dir / "tests")], text=True)
    image = result.splitlines()[-1]
    require(re.fullmatch(r"sha256:[a-f0-9]{64}", image), "missing verifier image digest")
    (directory / "image.txt").write_text(image + "\n")
    subprocess.run(["docker", "run", "--rm", "--network", "none", "--read-only",
                    "--user", f"{os.getuid()}:{os.getgid()}",
                    "--cpus=1", "--memory=1g", "--pids-limit=128", "--cap-drop=ALL",
                    "--security-opt=no-new-privileges", "--tmpfs", "/tmp:rw,noexec,size=128m",
                    "-v", f"{entries}:/entries:ro", "-v", f"{out}:/out", image,
                    "python3", "/tests/match.py"], check=True)
    verify(directory)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="new directory, visible to the Docker daemon")
    parser.add_argument("trials", type=Path, nargs="*", help="Harbor trial directories A and B, in order")
    parser.add_argument("--verify", action="store_true", help="verify a saved match without running bots")
    args = parser.parse_args()
    if args.verify:
        if args.trials:
            parser.error("--verify expects only the match directory")
        verify(args.directory)
    else:
        if len(args.trials) != 2:
            parser.error("provide exactly two Harbor trial directories")
        run(args.directory.resolve(), dict(zip(("A", "B"), (p.resolve() for p in args.trials))))
    report = args.directory / "report/report.json"
    print("Verified", report)
    print(json.dumps({k: v for k, v in read(report).items() if k != "games"}, indent=2))
