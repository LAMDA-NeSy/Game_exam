"""Preflight for Soccer Arena's single-stage development tasks."""
import hashlib
from pathlib import Path

import files_image
import task_conventions as tc

ROOT = Path(__file__).resolve().parents[1]
BENCHMARK = ROOT / "game_first_exam/benchmarks/soccer-arena"
PROTOCOL = "soccer-arena-program/1.0"


def validate_program_task(task, config, instance, mode):
    meta = config["metadata"]
    agent = config["agent"]
    verifier = config["verifier"]
    live = instance["family"] == "vs-baseline"
    protocol = "soccer-arena-live/1.0" if live else PROTOCOL
    if (instance["benchmark"] != "soccer-arena" or mode != ("realtime" if live else "standard")
            or meta.get("protocol") != protocol or meta.get("instance_seed") != instance["seed"]
            or agent["timeout_sec"] != instance["development_s"]
            or agent.get("network_mode") != "allowlist"
            or verifier.get("environment_mode") != "separate" or verifier.get("network_mode") != "no-network"
            or instance["practice_opponent_sha256"] != hashlib.sha256(
                (BENCHMARK / "kit/fixed_opponent.js").read_bytes()).hexdigest()
            or instance["initial_state_sha256"] != hashlib.sha256((BENCHMARK / "SOURCE.json").read_bytes()).hexdigest()):
        raise ValueError(f"{task.name}: invalid Soccer Arena task configuration")
    expected = {
        "environment/Dockerfile": {"/app/soccer/" + f: BENCHMARK / f for f in
             ("package.json", "adapter.js", "play.js", "kit/practice", "kit/ARENA_BRAIN_API.md", "kit/fixed_opponent.js",
              "native/server/arena/match.js", "native/roster.json")},
        "tests/Dockerfile": {"/tests/" + f: BENCHMARK / f for f in
             ("development_grader.py", "instance_schema.py", "metric_rules.py")},
    }
    if live:
        expected["environment/Dockerfile"] = {
            "/usr/local/bin/arena-live": BENCHMARK / "kit/arena-live",
            "/app/soccer/kit/ARENA_BRAIN_API.md": BENCHMARK / "kit/ARENA_BRAIN_API.md",
        }
    for file, bindings in expected.items():
        actual, errors = files_image.copied_from(task / file)
        if (errors or any(actual.get(dest) != src for dest, src in bindings.items())
                or (live and file == "environment/Dockerfile" and actual != bindings)):
            raise ValueError(f"{task.name}: stale frozen bindings in {file}: {errors}")
    if (task / "DIGEST").read_text().strip() != tc.digest(task):
        raise ValueError(f"{task.name}: stale task digest")
