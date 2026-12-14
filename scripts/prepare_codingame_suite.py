"""Stage a registered CodinGame suite as a native Harbor job."""
import argparse
from pathlib import Path
import subprocess

import run_codingame_exam as exam


def options_parser():
    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    parser.add_argument("--codingame-native", type=Path)
    parser.add_argument("--codingame-schedule", type=Path)
    parser.add_argument("--codingame-agent-base")
    parser.add_argument("--codingame-agent-host", action="append")
    parser.add_argument("--codingame-timing-cpus")
    parser.add_argument("--codingame-oracle", action="store_true")
    parser.add_argument("--codingame-freeze-solo", action="store_true")
    return parser


def prepare(suite, rows, args, output, *, build=True):
    if not args.codingame_native:
        raise ValueError("CodinGame requires --codingame-native")
    native = args.codingame_native.resolve(strict=True)
    exam.validate_native(native)
    names = [row["family"] for row in rows]
    required = [name for name in names if name not in exam.OPTIMIZATION_EXAMS
                and not (args.codingame_freeze_solo and exam.EXAMS[name]["seats"] == 1)]
    if required and not args.codingame_schedule:
        raise ValueError("CodinGame requires --codingame-schedule for these exams")
    schedule = exam.load_schedule(args.codingame_schedule, required) if args.codingame_schedule else {}
    if not args.codingame_oracle and any("upstream_boss" in schedule[name]["styles"] for name in required):
        raise ValueError("Upstream Boss is reserved for oracle smoke trials")
    cpus = (args.codingame_timing_cpus or "").split(",") if args.codingame_timing_cpus else []
    if cpus and (len(set(cpus)) != 3 or len(cpus) != 3 or not all(cpu.isdecimal() for cpu in cpus)):
        raise ValueError("--codingame-timing-cpus requires three distinct CPU IDs")

    if output.exists() or output.with_suffix(".tasks").exists():
        raise ValueError("Choose a fresh CodinGame output path")
    if build:
        subprocess.run(["docker", "image", "tag", exam.BASE_SOURCE, exam.BASE], check=True)
        if args.codingame_agent_base:
            subprocess.run(["docker", "image", "inspect", "--format", "{{.Id}}",
                            args.codingame_agent_base], check=True)
    args.suite_metadata = (
        f'suite = "{suite["name"]}"\nsuite_version = "{suite["version"]}"\ntrack = "{suite["track"]}"\n'
    )
    args.track = suite["track"]
    args.formal_schedule = schedule
    args.tournament_authors = True
    args.freeze_solo = args.codingame_freeze_solo
    args.release_solo = True
    args.agent_config = not args.codingame_oracle
    args.agent_base = args.codingame_agent_base
    args.allow_agent_host = args.codingame_agent_host
    args.seabed_cpus = cpus
    task_root = output.with_suffix(".tasks")
    task_root.mkdir(parents=True, mode=0o700)
    tasks = []
    for row in rows:
        path = task_root / row["name"]
        exam.make_task(path, native, row["family"], "practice", args)
        tasks.append({"path": str(path), "source": row["benchmark"]})
    exam.write(output, exam.as_json({"tasks": tasks, "n_attempts": 1,
                                     "n_concurrent_trials": 1, "retry": {"max_retries": 0}}))
    return output
