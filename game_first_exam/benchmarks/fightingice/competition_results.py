"""Validate Arena results against native engine evidence."""
import csv
import json
from pathlib import Path
import sys


ARENA_PROFILE = "fightingice-arena-v1"
CHARACTER = "GARNET"
NATIVE_COACH = "MctsAi23i"
ROUND_COUNTS = {"practice": 1, "arena": 3}


def match_round_count(match):
    # Retain the v1 schedule fields so existing Arena runs still verify.
    if (match["league"] not in ROUND_COUNTS or match["track"] != "rushdown"
            or match["character"] != CHARACTER):
        raise ValueError("expected a GARNET Arena practice or tournament match")
    return ROUND_COUNTS[match["league"]]


def controller_sides(match):
    return {side for side in (1, 2)
            if match["league"] == "arena" or match[f"p{side}"] != NATIVE_COACH}


def read_native_match(log, match):
    rounds = match_round_count(match)
    point_file, = (log / "point").glob("*.csv")
    with point_file.open(newline="") as stream:
        points = [tuple(map(int, row)) for row in csv.reader(stream)]
    if len(points) != rounds or any(len(row) != 4 or row[0] != i or not 1 <= row[3] <= 3600
                                    or max(row[1:3]) > 400 for i, row in enumerate(points, 1)):
        raise ValueError(f"invalid {rounds}-round native point CSV")
    return {"points": points}


def verify_evidence(folder, match):
    native = read_native_match(folder / "engine/log", match)
    recorded = json.loads((folder / "match-result.json").read_text())
    callbacks = recorded.pop("callbacks")
    points = [list(row) for row in native["points"]]
    if recorded != {"points": points}:
        raise ValueError("engine result disagrees with native CSVs")
    expected = {str(side) for side in controller_sides(match)}
    if set(callbacks) != expected:
        raise ValueError("missing or unknown callback evidence")
    arena = match["league"] == "arena"
    exits = json.loads((folder / "controller-exits.json").read_text()) if arena else {}
    if arena and (set(exits) != expected or any(type(code) is not int for code in exits.values())):
        raise ValueError("missing or invalid controller exit evidence")
    forfeits = []
    for side, record in sorted(callbacks.items()):
        failed = record["controller_disconnected"]
        if (type(failed) is not bool or record["round_results"] != points
                or type(record["callbacks"]) is not int or record["callbacks"] < 1):
            raise ValueError("native round callbacks disagree with the point CSV")
        if failed or exits.get(side, 0) != 0:
            if not arena:
                raise ValueError("controller failed")
            forfeits.append(match[f"p{side}"])
    if arena:
        native["forfeits"] = forfeits
    return native


if __name__ == "__main__":
    print(json.dumps(verify_evidence(Path(sys.argv[1]), json.loads(sys.argv[2]))))
