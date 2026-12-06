"""Train a FightingICE controller, then run a sealed GARNET tournament."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from fcntl import LOCK_EX, LOCK_NB, flock
from itertools import combinations
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory, mkdtemp

from arena_training import train
from arena_runtime import (
    HERE, RELEASES, docker, dump, install, load_native_profile, outside_checkout,
    public_tables, run_match, snapshot,
)
from competition_results import ARENA_PROFILE, CHARACTER, verify_evidence


def schedule(names):
    if (len(names) < 2 or len(set(names)) != len(names)
            or any(not re.fullmatch(r"[a-z][a-z0-9-]{0,31}", name) for name in names)):
        raise ValueError("supply at least two distinct lowercase tournament names")
    return [
        dict(track="rushdown", league="arena", character=CHARACTER, p1=p1, p2=p2, game=number)
        for number, (a, b) in enumerate(combinations(sorted(names), 2), 1)
        for p1, p2 in ((a, b), (b, a))
    ]


def report(rows, results, models):
    controllers = {
        name: dict(points=0, wins=0, draws=0, losses=0, round_difference=0, hp_difference=0)
        for name in sorted({row[side] for row in rows for side in ("p1", "p2")})
    }
    matches = []
    for row, result in zip(rows, results, strict=True):
        p1, p2 = row["p1"], row["p2"]
        forfeits = set(result["forfeits"])
        round_difference = sum((a > b) - (a < b) for _, a, b, _ in result["points"])
        hp_difference = sum(a - b for _, a, b, _ in result["points"])
        awarded = {}
        for name, sign in ((p1, 1), (p2, -1)):
            totals = controllers[name]
            if forfeits:
                outcome = "losses" if name in forfeits else "wins"
            else:
                net = sign * round_difference
                outcome = "wins" if net > 0 else "losses" if net < 0 else "draws"
                totals["round_difference"] += net
                totals["hp_difference"] += sign * hp_difference
            totals[outcome] += 1
            awarded[name] = {"wins": 3, "draws": 1, "losses": 0}[outcome]
            totals["points"] += awarded[name]
        matches.append({**row, "rounds": result["points"], "match_points": awarded,
                        "forfeits": result["forfeits"]})

    def ranking(name):
        totals = controllers[name]
        return (-totals["points"], -totals["round_difference"], -totals["hp_difference"])

    standings, previous = [], None
    for index, name in enumerate(sorted(controllers, key=ranking), 1):
        score = ranking(name)
        if score != previous:
            standings.append({"rank": index, "controllers": []})
        standings[-1]["controllers"].append(name)
        previous = score
    return dict(profile=ARENA_PROFILE, league="arena", track="rushdown", audio=False,
                models=models, controllers=controllers, matches=matches, standings=standings)


def plan(output, assignments):
    rows = schedule([name for name, _ in assignments])
    manifests = {}
    for name, root in assignments:
        sealed = json.loads((root / "submission.json").read_text())
        if sealed["profile"] != ARENA_PROFILE or snapshot(root / "submission") != sealed["sha256"]:
            raise ValueError(f"{name}: the sealed submission does not match its manifest")
        manifests[name] = sealed
    output.mkdir()
    (output / "controllers").mkdir()
    for name, root in assignments:
        if snapshot(root / "submission", output / "controllers" / name) != manifests[name]["sha256"]:
            raise ValueError(f"{name}: submission changed during snapshot")
    dump(output / "schedule.json", rows)
    dump(output / "provenance.json", dict(profile=ARENA_PROFILE, release_sha256=dict(RELEASES),
         controller_sha256={name: sealed["sha256"] for name, sealed in manifests.items()},
         models={name: sealed["model"] for name, sealed in manifests.items()}))
    return rows


def frozen(output):
    provenance = json.loads((output / "provenance.json").read_text())
    hashes = provenance["controller_sha256"]
    rows = schedule(list(hashes))
    if (provenance["profile"] != ARENA_PROFILE or provenance["release_sha256"] != dict(RELEASES)
            or json.loads((output / "schedule.json").read_text()) != rows):
        raise ValueError("tournament provenance or schedule disagrees with the frozen roster")
    for name, expected in hashes.items():
        if snapshot(output / "controllers" / name) != expected:
            raise ValueError(f"{name}: frozen controller files changed")
    return rows, provenance


def checked_match(folder, row):
    recorded = json.loads((folder / "verified.json").read_text())
    native = verify_evidence(folder, row)
    if recorded != json.loads(json.dumps(native)):
        raise ValueError(f"{folder.name}: native evidence disagrees with the verified match")
    return recorded


def summarize(output):
    rows, provenance = frozen(output)
    results = [checked_match(output / f"{index:04d}", row) for index, row in enumerate(rows, 1)]
    return report(rows, results, provenance["models"])


def runtime(tmp, args, image=None):
    engine, moves = tmp / "engine", tmp / "moves"
    install(engine, [args.release, args.resources])
    public_tables(args.resources, moves)
    if image is None:
        image = docker("build", "--quiet", "-f", str(HERE / "arena.Dockerfile"), str(HERE),
                       capture_output=True, text=True, timeout=900).stdout.strip()
    return engine, moves, image


def play_tournament(output, args):
    with (output / ".run.lock").open("a") as lock:
        try:
            flock(lock, LOCK_EX | LOCK_NB)
        except BlockingIOError as error:
            raise ValueError("another process is running this tournament") from error
        return _play_tournament(output, args)


def _play_tournament(output, args):
    rows, provenance = frozen(output)
    setups = {name: output / "controllers" / name for name in provenance["controller_sha256"]}
    with TemporaryDirectory(prefix="ftg-tournament-") as tmp:
        engine, moves, image = runtime(Path(tmp), args, provenance.get("image"))
        if "image" not in provenance:
            provenance["image"] = image
            pending = output / ".provenance.json"
            dump(pending, provenance)
            pending.replace(output / "provenance.json")
        def play(assignment):
            index, row = assignment
            folder = output / f"{index:04d}"
            if folder.exists():
                checked_match(folder, row)
                return
            print(f"Match {index}/{len(rows)}: {row['p1']} vs {row['p2']}", flush=True)
            attempt = Path(mkdtemp(prefix=f"attempt-{index:04d}-", dir=output))
            result = run_match(attempt / "match", setups, engine, moves, image, row)
            dump(attempt / "match" / "verified.json", result)
            (attempt / "match").rename(folder)
            attempt.rmdir()

        with ThreadPoolExecutor(max_workers=args.workers) as workers:
            # Only start one batch at a time so an infrastructure failure stops
            # the remaining schedule while preserving completed matches.
            for offset in range(0, len(rows), args.workers):
                list(workers.map(play, enumerate(rows[offset:offset + args.workers], offset + 1)))
    result = summarize(output)
    pending = output / ".leaderboard.json"
    dump(pending, result)
    pending.replace(output / "leaderboard.json")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    author = sub.add_parser("train", help="iterate against three coaches in a native Harbor session")
    author.add_argument("--model", type=Path, required=True)
    author.add_argument("--seconds", type=int, default=1800)
    author.add_argument("--output", type=Path, required=True)
    register = sub.add_parser("plan", help="freeze the schedule and submitted code")
    register.add_argument("--output", type=Path, required=True)
    register.add_argument("entries", nargs="+", metavar="NAME=TRAINING_DIR")
    run = sub.add_parser("run", help="play or resume a frozen tournament")
    sub.add_parser("summarize", help="recompute the leaderboard from native evidence").add_argument("output", type=Path)
    run.add_argument("output", type=Path)
    run.add_argument("--workers", type=int, default=1)
    for command in (author, run):
        command.add_argument("--release", type=Path, required=True)
        command.add_argument("--resources", type=Path, required=True)
    args = parser.parse_args()
    output = outside_checkout(args.output)
    if args.command == "train":
        if args.seconds < 1:
            author.error("--seconds must be positive")
        profile = load_native_profile(args.model)
        with TemporaryDirectory(prefix="ftg-training-") as tmp:
            engine, moves, image = runtime(Path(tmp), args)

            def play(destination, setups, match, *, timeout):
                return run_match(destination, setups, engine, moves, image, match, timeout=timeout)

            train(output, args.resources, profile, args.seconds, play)
        print(output / "submission.json")
    elif args.command == "plan":
        if any("=" not in entry or not entry.split("=", 1)[1] for entry in args.entries):
            register.error("use NAME=TRAINING_DIR for each sealed controller")
        assignments = [(name, Path(path)) for name, path in (entry.split("=", 1) for entry in args.entries)]
        print(f"Scheduled {len(plan(output, assignments))} matches in {output}")
    elif args.command == "run":
        if args.workers < 1:
            run.error("--workers must be positive")
        print(json.dumps(play_tournament(output, args)["standings"], indent=2))
    else:
        print(json.dumps(summarize(output), indent=2))


if __name__ == "__main__":
    main()
