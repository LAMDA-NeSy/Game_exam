"""Execute the native referee and export only trusted result metadata."""
import hashlib
import itertools
import json
import math
import os
from pathlib import Path
import stat
import subprocess
import sys

ROOT = Path("/opt/codingame")
DATA = Path("/data")
MAX_SOURCE = 256 * 1024


def load(path):
    return json.loads(path.read_text())


def save(path, value):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")
    tmp.replace(path)


def score(scores, seat):
    mine = scores[seat]
    opponents = [value for index, value in enumerate(scores) if index != seat]
    return sum((mine > opponent) + 0.5 * (mine == opponent) for opponent in opponents) / len(opponents)


def statement(exam, style):
    if style == "upstream_boss":
        if exam == "locm":
            return f"{ROOT}/java/bin/java -Xmx32m -cp {ROOT}/boss Player"
        return f"python3 -I -u {ROOT}/boss/Boss.py"
    return f"python3 -I -u {ROOT}/baseline.py {exam} {style}"


def cpu_counters():
    path = Path("/sys/fs/cgroup/cpu.stat")
    if not path.is_file():
        return {}
    return {key: int(value) for key, value in (row.split() for row in path.read_text().splitlines())}


def native(config, exam, phase, number, order, directory, bot):
    placement = order.index("submission")
    seed = config.get(f"{phase}_seed", 0)
    case = config.get(f"{phase}_case", "-")
    if case != "-":
        case = str(ROOT / "case" / case)
        if exam == "minesweeper":
            data = load(Path(case))["testIn"]
            seed = int(data) if data != "testIn" else 0
    game = directory / "game.json"
    command = [
        str(ROOT / "java/bin/java"), "-XX:+UseSerialGC", "-Xmx384m",
        "--add-opens=java.base/java.lang=ALL-UNNAMED",
        f"-Dgameexam.minesweeper.seed={seed}", f"-Djava.io.tmpdir={directory}", f"-Dgameexam.exam={exam}", f"-Dgameexam.viewer={str(phase == 'formal').lower()}",
        "-cp", f"{ROOT}/classes:{ROOT}/deps/*",
        "com.codingame.gameengine.runner.Match", str(game), str(config["league"]), str(seed), case,
        *(bot if role == "submission" else statement(exam, role) for role in order),
    ]
    if config.get("backend") == "meanmax-legacy":
        command = [sys.executable, "-I", str(ROOT / "legacy_match.py"), str(game), str(seed),
                   *(bot if role == "submission" else statement(exam, role) for role in order)]
    before = cpu_counters()
    with (directory / "referee.log").open("wb") as log:
        subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, timeout=180 if phase == "formal" else 60, check=True)
    counters = {key: value - before[key] for key, value in cpu_counters().items() if key in before}
    result = load(game)
    if result.get("failCause") or not result.get("views"):
        raise ValueError(f"Referee failure in match {number}")
    if phase == "formal" and not (Path(f"/wire/{number}") / "launched").exists():
        raise ValueError(f"Isolated submission process failed to launch in match {number}")
    scores = [result["scores"][str(i)] for i in range(len(order))]
    points = None
    if len(order) == 1:
        metadata = result.get("metadata") or "{}"
        if exam in {"blockout", "minesweeper"}:
            points = float(scores == [1])
        else:
            points = float((json.loads(metadata) if isinstance(metadata, str) else metadata).get("Points" if exam == "bender" else "points", 0))
        if not math.isfinite(points) or points < 0:
            raise ValueError("Invalid native optimization score")
    return {
        "seat_order": list(order), "submission_seat": placement, "scores": scores,
        "points": points, "timeout": native_timeout(result), "case": Path(case).name, "seed": seed, "views": len(result["views"]),
        "referee_cpu": counters,
        "replay": f"match-{number}/codingame/test.html"
        if phase == "formal" and not config.get("backend") else "game.json",
    }


def native_timeout(game):
    summaries = " ".join(filter(None, game.get("summaries", []))).lower()
    tooltips = ((tooltip.get("text") or "").strip().lower() for tooltip in game.get("tooltips", []))
    diagnostic = str((game.get("summaries", []), game.get("errors", {}))).lower()
    return ("timeout" in summaries or any(item in {"timeout", "timeout!"} for item in tooltips)
            or "timed out" in diagnostic or "in time" in diagnostic)


def solo_reward(exam, scores, points, target, *, timeout=False):
    if scores != [1] or (exam == "selenia" and timeout):
        return 0.0
    if exam in {"blockout", "minesweeper"}:
        return 1.0
    if exam == "bender":
        if points <= 0:
            raise ValueError("Successful Bender run has no program length")
        return min(1.0, target / points)
    return min(1.0, points / target)


def freeze():
    fd = os.open("/submission/bot.py", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as candidate:
        if not stat.S_ISREG(os.fstat(candidate.fileno()).st_mode):
            raise ValueError("Submission must be a regular file")
        source = candidate.read(MAX_SOURCE + 1)
    if not source.strip() or len(source) > MAX_SOURCE:
        raise ValueError("Submission is empty or too large")
    compile(source, "bot.py", "exec")
    return source


def run_formal(config, exam):
    DATA.mkdir(exist_ok=True)
    rules = load(ROOT / "judging.json")
    summary = {
        "exam": exam, "condition": rules["condition"], "revision": config["revision"],
        "leaderboard_eligible": False, "measurement": "single-schedule trial",
        "status": "invalid_submission", "submission_sha256": None, "matches": [], "reward": 0.0,
    }
    evidence = Path("/practice-evidence/sessions.jsonl")
    sessions = [json.loads(line) for line in evidence.read_text().splitlines()] if evidence.exists() else []
    save(DATA / "practice-receipts.json", sessions)
    if not any(r.get("exam")==exam and r.get("views",0)>0 for r in sessions):
        summary["status"]="no_practice"
        save(DATA/"summary.json",summary)
        return
    try:
        source = freeze()
    except (OSError, ValueError, SyntaxError, RecursionError):
        save(DATA / "summary.json", summary)
        return
    summary["submission_sha256"] = hashlib.sha256(source).hexdigest()
    (DATA / "frozen-bot.py").write_bytes(source)
    if rules.get("tournament_author"):
        summary.update(status="frozen", measurement="tournament authoring", reward=0.0)
        save(DATA / "summary.json",summary)
        return
    if config["seats"] == 1:
        cases = config.get("formal_cases") or [config["formal_case"]]
        schedule = [(("submission",), case) for case in cases]
    else:
        schedule = [(order, "-") for order in itertools.permutations(["submission", *config["styles"]])]
    for number, (order, case) in enumerate(schedule):
        directory = DATA / f"match-{number}"
        directory.mkdir()
        wire = Path(f"/wire/{number}")
        (wire / "bot.py").write_bytes(source)
        (wire / "bot.py").chmod(0o444)
        bot = f"python3 -I -u {ROOT}/seat.py proxy {wire}"
        summary["matches"].append(native({**config, "formal_case": case}, exam, "formal", number, order, directory, bot))
    if config["seats"] > 1:
        scores = [score(row["scores"], row["submission_seat"]) for row in summary["matches"]]
        summary["reward"] = sum(scores) / len(scores)
    else:
        scores = [solo_reward(exam, row["scores"], row["points"], rules["target_points"], timeout=row["timeout"])
                  for row in summary["matches"]]
        summary["reward"] = sum(scores) / len(scores)
    summary["status"] = "completed"
    save(DATA / "summary.json", summary)


if __name__ == "__main__":
    if sys.argv[1:] != ["formal"]:
        raise SystemExit("usage: match.py formal")
    config = load(ROOT / "exam.json")
    run_formal(config, config["id"])
