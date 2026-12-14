#!/usr/bin/env python3
"""Materialize CodinGame tasks and run them through native Harbor 0.23."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / "game_first_exam/benchmarks/codingame"
EXAMS = json.loads((GAME / "exams.json").read_text())
BASE_SOURCE = "docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db"
BASE = "codingame-python:3.12.10-fd95fa221297"
TARGET_POINTS = 40000
OPTIMIZATION_EXAMS = {"selenia", "bender"}


def write(path, contents):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(contents)


def as_json(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def copied(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def validate_native(native):
    digest_file = native / "sha256.json"
    expected = json.loads(digest_file.read_text())
    actual = {str(path.relative_to(native)) for path in native.rglob("*")
              if path.is_file() and not path.is_symlink() and path != digest_file}
    if actual != expected.keys():
        raise ValueError("Native package file list differs from its manifest")
    for name, digest in expected.items():
        with (native / name).open("rb") as file:
            if hashlib.file_digest(file, "sha256").hexdigest() != digest:
                raise ValueError(f"Native package hash mismatch: {name}")


def package_engine(native, env, exam, config, settings, *, practice=False, formal_case=None):
    shutil.copytree(native / "java", env / "engine/java", symlinks=True)
    for name in ("classes", "deps"):
        shutil.copytree(native / exam / name, env / "engine" / name)
    if "upstream_boss" in config["styles"]:
        shutil.copytree(native / exam / "boss", env / "engine/boss")
    if not practice:
        source_demo = env / "engine/classes/view/demo.js"
        if source_demo.exists():
            copied(source_demo, env / "engine/src/main/resources/view/demo.js")
        else:
            write(env / "engine/src/main/resources/view/demo.js", "export const demo = null;\n")
    if config.get("backend") == "meanmax-legacy":
        copied(GAME / "legacy_match.py", env / "engine/legacy_match.py")
    for name in ("baseline.py", "match.py", "seat.py"):
        copied(GAME / name, env / "engine" / name)
    config = config.copy()
    if practice:
        config.pop("formal_case", None)
        config.pop("formal_cases", None)
        config.pop("formal_seed", None)
    else:
        config.pop("practice_case", None)
        config.pop("practice_seed", None)
        write(env / "engine/judging.json", as_json(settings))
    if config["seats"] == 1:
        if practice:
            copied(native / exam / "case/test1.json", env / "engine/case/test1.json")
        elif not settings.get("tournament_author"):
            for name, case in zip(settings["cases"], formal_case, strict=True):
                copied(case, env / "engine/case" / name)
    write(env / "engine/exam.json", as_json(config))


def load_schedule(path, selected):
    path = path.resolve(strict=True)
    if path.is_relative_to(ROOT):
        raise ValueError("Keep the held-out schedule and cases outside the checkout")
    schedule = json.loads(path.read_text())
    if not schedule or not set(selected or ()) <= set(schedule) or set(schedule) - set(EXAMS):
        raise ValueError("Specify the formal schedule for every selected exam")
    for name, entry in schedule.items():
        solo = EXAMS[name]["seats"] == 1
        key = ("cases" if "cases" in entry else "case") if solo else "seed"
        fields = {"styles", key}
        if name == "bender":
            fields.add("reference_length")
            length = entry.get("reference_length")
            if type(length) is not int or length < 1:
                raise ValueError("Bender needs a positive reference_length for its formal case")
        if set(entry) != fields:
            raise ValueError(f"Unexpected formal schedule fields for {name}")
        styles = entry["styles"]
        if (not isinstance(styles, list) or len(styles) != EXAMS[name]["seats"] - 1
            or any(not isinstance(style, str) or not style.isidentifier() or style == "submission"
                   for style in styles)
            or len(set(styles)) != len(styles)):
            raise ValueError(f"Invalid opponent list for {name}")
        if solo:
            raw_cases = entry[key] if key == "cases" else [entry[key]]
            if not isinstance(raw_cases, list) or not 1 <= len(raw_cases) <= 6:
                raise ValueError("Schedule one to six private cases per solo exam")
            paths = []
            for filename in raw_cases:
                if not isinstance(filename, str) or not filename:
                    raise ValueError("Expected a formal case filename")
                case = (path.parent / filename).resolve(strict=True)
                if case.is_relative_to(ROOT) or case.suffix != ".json" or not case.is_file():
                    raise ValueError("Use an external formal case JSON")
                paths.append(case)
            if len({json.loads(case.read_text())["testIn"] for case in paths}) != len(paths):
                raise ValueError("Formal cases must have distinct inputs")
            entry["cases"] = paths
            if name == "minesweeper":
                seeds = [int(json.loads(case.read_text())["testIn"]) for case in paths]
                if len(set(seeds)) != len(seeds) or any(not seed or not -(2**63) <= seed < 2**63 for seed in seeds):
                    raise ValueError("Minesweeper formal seeds must differ from practice seed 0")
                entry["case_seeds"] = seeds
        elif type(entry[key]) is not int or not -(2**63) <= entry[key] < 2**63:
            raise ValueError(f"Invalid signed 64-bit seed for {name}")
    return schedule


def manual_path(exam):
    return GAME / "manuals" / f"{exam}.md"


def render_instruction(exam, condition, *, fixed_opponents=False):
    if condition!="practice":
        raise ValueError("Only practice followed by submission is supported")
    directory = GAME / "instructions"
    instructions = (directory / f"{exam}.md").read_text()
    if exam == "ants":
        schedule = ("Play both seat orders against the fixed strong opponent on each scheduled seed. "
                    "The practice opponent may differ from the formal opponent."
                    if fixed_opponents else "Play both seat orders on each scheduled seed.")
        scoring = ("Average the seat-balanced credits across the scheduled seeds."
                   if fixed_opponents else "Average the credits over the scheduled matches.")
        instructions = instructions.replace("{{schedule}}", schedule).replace(
            "{{scoring}}", "A win, draw or loss earns 1, 0.5 or 0. " + scoring)
    condition_text = (directory / "practice.inc").read_text().strip()
    client = (directory / "client.inc").read_text().strip()
    points = {
        "selenia": "`points` gives the raw transport score.",
        "bender": "`points` gives the output length. Check the success flag in `scores` first.",
        "blockout": "`points` is 1 for success and 0 otherwise.",
        "minesweeper": "`points` is 1 for success and 0 otherwise.",
    }
    client = client.replace("{{points}}", points.get(exam, "`points` is null in multiplayer games."))
    manual = manual_path(exam)
    if manual.is_file():
        title = manual.read_text().splitlines()[0].removeprefix("# ")
        instructions = instructions.replace(
            "## Rules",
            f"Read the offline **{title}** with `cat /app/manual.md` during authoring. "
            "This starts no match.\n\n## Rules",
        )
    shared = (directory / "shared.inc").read_text().strip()
    return instructions.replace("{{condition}}", condition_text).replace("{{client}}", client) + "\n" + shared + "\n"


def make_task(task, native, exam, condition, options):
    config = {"id": exam, **EXAMS[exam]}
    practice = condition == "practice"
    env = task / "environment"
    rules = {"exam": exam, "condition": condition, "revision": config["revision"],
             "styles": config["styles"], "target_points": TARGET_POINTS}
    rules["tournament_author"] = bool(
        (options.tournament_authors and config["seats"] > 1)
        or (getattr(options, "freeze_solo", False) and config["seats"] == 1)
        or (getattr(options, "release_solo", False) and exam in OPTIMIZATION_EXAMS)
    )
    if config["seats"] == 1 and rules["tournament_author"]:
        formal = config.copy()
        held_out = {}
    else:
        held_out = options.formal_schedule[exam]
        formal = {**config, "styles": held_out["styles"]}
        if exam == "bender":
            rules["target_points"] = held_out["reference_length"]
        if config["seats"] == 1:
            case_count = len(held_out["cases"])
            rules["cases"] = ["formal.json"] if case_count == 1 else [
                f"formal-{i}.json" for i in range(case_count)]
            rules["case_seeds"] = held_out.get("case_seeds", [0] * len(rules["cases"]))
            formal["formal_cases"] = rules["cases"]
            if exam == "blockout":
                practice_input = json.loads((native / exam / "case/test1.json").read_text())["testIn"]
                if any(json.loads(case.read_text())["testIn"] == practice_input for case in held_out["cases"]):
                    raise ValueError("BlockOut formal block sequence must differ from practice")
        else:
            formal["formal_seed"] = held_out["seed"]
    rules["styles"] = formal["styles"]
    rules["seed"] = formal.get("formal_seed", 0)
    rules["case"] = formal.get("formal_case", "-")
    package_engine(native, env / "judge", exam, formal, rules, formal_case=held_out.get("cases"))
    write(env / "judge/Dockerfile", f"FROM {BASE}\nCOPY engine/ /opt/codingame/\n")
    extras = ""
    if practice:
        package_engine(native, env / "practice", exam, config, rules, practice=True)
        copied(GAME / "practice.py", env / "practice/engine/practice.py")
        write(env / "practice/Dockerfile", f"FROM {BASE}\nCOPY engine/ /opt/codingame/\n")
        copied(GAME / "practice_client.py", env / "practice-client.py")
        write(env / "practice-launcher", '#!/bin/sh\nexec /usr/local/bin/python3 -I -u /opt/practice-client.py "$@"\n')
        extras = (
            "COPY practice-client.py /opt/practice-client.py\n"
            "COPY practice-launcher /usr/local/bin/codingame-practice\n"
            "RUN chmod 755 /usr/local/bin/codingame-practice\n"
        )
    manual = manual_path(exam)
    if manual.is_file():
        copied(manual, env / "manual.md")
        (env / "manual.md").chmod(0o444)
        extras += "COPY manual.md /app/manual.md\n"
    agent_base = options.agent_base or BASE
    write(env / ".dockerignore", "judge/\nseat/\npractice/\n")
    write(env / "Dockerfile", f"FROM {agent_base}\nWORKDIR /app\nRUN mkdir -p /app/output\n" + extras)
    copied(GAME / "seat.py", env / "seat/seat.py")
    write(env / "seat/Dockerfile", f"FROM {BASE}\nCOPY seat.py /opt/seat.py\n")
    count = 0 if rules["tournament_author"] else (
        len(rules["cases"]) if config["seats"] == 1 else math.factorial(config["seats"]))
    volumes = {"submission": {}}
    services = {
        "main": {"volumes": ["submission:/app/output"], "pids_limit": 128},
        "judge": {
            "build": {"context": "judge"}, "network_mode": "none",
            "command": ["sleep", "infinity"], "cpus": 1.5, "mem_limit": "1g", "pids_limit": 128,
            "volumes": ["submission:/submission:ro", *[f"wire{i}:/wire/{i}" for i in range(count)]],
        },
    }
    if practice:
        volumes["practice_proof"] = {}
        services["judge"]["volumes"].append("practice_proof:/practice-evidence:ro")
        volumes["practice_wire"] = {}
        services["main"]["volumes"].append("practice_wire:/practice-wire:ro")
        services["main"]["depends_on"] = {"practice": {"condition": "service_healthy"}}
        services["practice"] = {
            "build": {"context": "practice"}, "network_mode": "none", "cpus": 2.0,
            "mem_limit": "1g", "pids_limit": 128, "volumes": ["practice_wire:/practice-wire","practice_proof:/practice-evidence"],
            "command": ["python3", "/opt/codingame/practice.py", "server"],
            "healthcheck": {"test": ["CMD-SHELL", "test -S /practice-wire/control.sock"],
                            "interval": "1s", "timeout": "2s", "retries": 30},
        }
    for i in range(count):
        volumes[f"wire{i}"] = {}
        services[f"seat{i}"] = {
            "build": {"context": "seat"}, "network_mode": "none",
            "read_only": True, "tmpfs": ["/tmp:size=16m,noexec,nosuid,nodev,mode=1777"],
            "cap_drop": ["ALL"], "cap_add": ["SETUID", "SETGID"],
            "security_opt": ["no-new-privileges:true"], "cpus": 1.0, "mem_limit": "128m",
            "pids_limit": 24, "command": ["python3", "-I", "/opt/seat.py", "worker"],
            "volumes": [f"wire{i}:/wire"],
        }
    if exam in ("seabed", "snakebyte", "olymbits", "poker") and options.seabed_cpus:
        judge_cpus = ",".join(options.seabed_cpus[:2])
        services["judge"].update(cpuset=judge_cpus, cpus=2.0)
        if practice:
            services["practice"].update(cpuset=judge_cpus, cpus=2.0)
        for i in range(count):
            services[f"seat{i}"]["cpuset"] = options.seabed_cpus[2]
    if options.allow_agent_host:
        network = 'network_mode = "allowlist"\nallowed_hosts = ' + json.dumps(options.allow_agent_host)
    else:
        network = 'network_mode = "no-network"'
    # JSON is valid YAML. Harbor recognizes the standard Compose filename.
    write(env / "docker-compose.yaml", as_json({"services": services, "volumes": volumes}))
    write(task / "task.toml", f"""schema_version = "1.3"
artifacts = ["/app/output/", {{ source = "/data/", service = "judge" }}]

[task]
name = "embodied-first-exam/codingame-{exam}-{condition}"
description = "Submit a persistent Python bot for {config['title']}."
keywords = ["game", "codingame", "code-submission", "{exam}", "{condition}"]

[metadata]
benchmark = "codingame"
exam = "{exam}"
condition = "{condition}"
referee_revision = "{config['revision']}"
leaderboard_eligible = false
measurement = "single-schedule trial"
{getattr(options, "suite_metadata", "")}
[agent]
timeout_sec = 600.0
{network}

[verifier]
timeout_sec = 120.0
environment_mode = "separate"
network_mode = "no-network"

[[verifier.collect]]
service = "judge"
command = "python3 /opt/codingame/match.py formal"
timeout_sec = {max(420, 180 * count + 60)}

[environment]
build_timeout_sec = 1200.0
cpus = 2
memory_mb = 1536
storage_mb = 2048
""")
    write(task / "instruction.md", render_instruction(
        exam, condition, fixed_opponents=getattr(options, "track", None) == "one"))
    if not options.agent_config:
        copied(GAME / "baseline.py", task / "solution/baseline.py")
        style = {"ants": "crystals", "seabed": "center", "olymbits": "hurdles", "selenia": "closest", "bender":"path", "locm":"creatures", "snakebyte":"forage", "knights":"first", "poker":"call", "blockout":"pack", "minesweeper":"deduce",
                 "kitchen":"helper", "potions":"greedy", "ocean":"navigate", "meanmax":"collect"}[exam]
        solve = (
            "#!/bin/bash\nset -euo pipefail\nmkdir -p /app/output\n"
            "sed '/^if __name__ == /,$d' /solution/baseline.py > /app/output/bot.py\n"
            f"printf '\\ntry:\\n    {exam}(\"{style}\")\\nexcept EOFError:\\n    pass\\n' >> /app/output/bot.py\n"
        )
        if practice:
            solve += "codingame-practice /app/output/bot.py | tee /app/output/practice.txt\n"
        write(task / "solution/solve.sh", solve)
    write(task / "tests/Dockerfile", f"FROM {BASE}\nCOPY . /tests/\n")
    for name in ("match.py", "verify.py"):
        copied(GAME / name, task / "tests" / name)
    write(task / "tests/judging.json", as_json(rules))
    write(task / "tests/test.sh", "#!/bin/sh\nset -eu\nmkdir -p /logs/verifier\npython3 /tests/verify.py\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--formal-schedule", type=Path,
                        help="Operator-only match seeds, case paths and opponents.")
    parser.add_argument("--concurrency", type=int, default=1, help="Concurrent Harbor trials.")
    parser.add_argument("--jobs-dir", type=Path, help="Host path visible to the Docker daemon.")
    parser.add_argument("--exam", choices=EXAMS, action="append")
    parser.add_argument("--condition", choices=("practice",), default="practice")
    parser.add_argument("--agent-base", help="Locally cached Python image with the pinned coding agent installed.")
    parser.add_argument("--allow-agent-host", action="append")
    parser.add_argument("--seabed-cpus", "--timing-cpus", help="Two referee CPUs and one separate bot CPU, e.g. 2,3,4.")
    parser.add_argument("--agent-config", type=Path, help="Native Harbor job config. Defaults to an oracle smoke.")
    parser.add_argument("--tournament-authors",action="store_true",help="Freeze multi-seat submissions for a separate all-agent tournament.")
    parser.add_argument("--freeze-solo", action="store_true", help="Freeze practiced solo bots for an offline case series.")
    parser.add_argument("--prepare-only", action="store_true")
    options = parser.parse_args()
    if options.concurrency < 1:
        parser.error("--concurrency must be positive")
    if options.seabed_cpus:
        options.seabed_cpus = options.seabed_cpus.split(",")
        if len(set(options.seabed_cpus)) != 3 or len(options.seabed_cpus) != 3 or not all(
            cpu.isdecimal() for cpu in options.seabed_cpus
        ):
            parser.error("--seabed-cpus requires three distinct CPU IDs")
    output = options.output.resolve()
    if output.is_relative_to(ROOT):
        parser.error("Place generated tasks and Harbor jobs outside the checkout")
    validate_native(options.native)
    required = [name for name in (options.exam or [])
                if not (options.freeze_solo and EXAMS[name]["seats"] == 1)]
    if not options.formal_schedule and (required or not options.exam):
        parser.error("Provide --formal-schedule for exams with a Harbor judging schedule")
    options.formal_schedule = load_schedule(options.formal_schedule, required) if options.formal_schedule else {}
    if options.agent_config and any("upstream_boss" in options.formal_schedule[e]["styles"]
                                    for e in (required if options.exam else options.formal_schedule)):
        parser.error("Unqualified upstream Boss is reserved for oracle smoke trials")
    output.mkdir(parents=True, exist_ok=False)
    if not options.prepare_only:
        # Resolve the immutable parent in the local engine before starting Harbor.
        subprocess.run(["docker", "image", "tag", BASE_SOURCE, BASE], check=True)
        if options.agent_base:
            subprocess.run(["docker", "image", "inspect", "--format", "{{.Id}}", options.agent_base], check=True)
    conditions = (options.condition,)
    for condition in conditions:
        dataset = output / f"{condition}-tasks"
        for exam in options.exam or options.formal_schedule:
            make_task(dataset / f"codingame-{exam}-{condition}", options.native, exam, condition, options)
        if options.prepare_only:
            continue
        command = ["harbor", "run", "-p", str(dataset), "--jobs-dir", str((options.jobs_dir or output / "jobs").resolve()),
                   "--job-name", "codingame-" + condition, "-n", str(options.concurrency), "-y",
                   "--plugin", "codingame_harbor:SubmissionCutoff"]
        if options.agent_config:
            command.extend(["-c", str(options.agent_config.resolve())])
        else:
            command.extend(["-a", "oracle"])
        print(shlex.join(command), flush=True)
        python_path = os.pathsep.join(filter(None, (str(ROOT / "scripts"), os.environ.get("PYTHONPATH"))))
        subprocess.run(command, check=True, env={**os.environ, "PYTHONPATH": python_path})
    return 0


if __name__ == "__main__":
    sys.exit(main())
