#!/usr/bin/env python3
"""Summarize complete CodinGame arena series without changing match records."""
import argparse
from collections import defaultdict
import hashlib
import itertools
import json
import math
from pathlib import Path
from statistics import mean

from run_codingame_arena import GAME, solo_reward
from match import score

# Only include games whose referee scores have meaningful magnitudes.
MARGIN_GAMES = {"ants", "kitchen", "meanmax", "olymbits", "potions", "seabed"}


def margin_score(gap, scale):
    return 50 + 50 * (gap / (scale + abs(gap)))


def load_scales(path):
    if path is None:
        return {}, None
    payload = path.read_bytes()
    spec = json.loads(payload)
    if set(spec) != {"schema", "games"} or spec["schema"] != "codingame-margin/1.0":
        raise ValueError("Invalid margin calibration schema")
    for exam, record in spec["games"].items():
        if (exam not in MARGIN_GAMES or set(record) != {"revision", "scale", "calibration"}
                or type(record["scale"]) not in (int, float) or not 0 < record["scale"] < math.inf
                or not isinstance(record["revision"], str) or not record["revision"]
                or not isinstance(record["calibration"], str) or not record["calibration"]):
            raise ValueError(f"Invalid calibrated margin for {exam}")
    return spec["games"], hashlib.sha256(payload).hexdigest()


def schedule_digest(roster):
    comparison = {key: roster[key] for key in ("exam", "revision", "seeds", "case_sha256", "case_targets")}
    comparison["fixed_opponents"] = [entrant["fixed_pool"] for entrant in roster["entrants"] if "fixed_pool" in entrant]
    return hashlib.sha256(json.dumps(comparison, sort_keys=True).encode()).hexdigest()


def summarize_series(path, track, catalog, scales):
    roster = json.loads((path / "roster.json").read_text())
    rows = json.loads((path / "results.json").read_text())
    exam, tested = roster["exam"], catalog["tested_seats"]
    seats = len(roster["entrants"])
    fixed = exam in catalog["fixed_opponent_games"]
    if (roster["track"] != track or roster["purpose"] != "practice_then_submit"
            or exam not in catalog["games"] or seats != tested + fixed
            or len(rows) < 20):
        raise ValueError(f"Incomplete or incompatible {track} series: {path}")
    proofs = roster["practice_proofs"]
    if len(proofs) != tested or any(
        not (0 <= proof.get("cutoff", {}).get("stopped_s", math.inf) <= 600
             and proof.get("cutoff", {}).get("budget_s") == 600)
        for proof in proofs
    ):
        raise ValueError(f"Missing 600-second cutoff proof: {path}")
    if fixed:
        opponent = roster["entrants"][-1]["fixed_pool"]
        if opponent["tier"] != "strong" or any(row["scores"][row["order"].index(tested)] < 0 for row in rows):
            raise ValueError("Ranked Ants requires Harvest to finish every match")

    if seats == 1:
        digests = [row["case_sha256"] for row in rows]
        if len(set(digests)) != len(rows) or digests != roster["case_sha256"]:
            raise ValueError(f"Incomplete case set: {path}")
        if any(row["order"] != [0] or len(row["scores"]) != 1 for row in rows):
            raise ValueError(f"Invalid solo result: {path}")
        credits = [solo_reward(exam, row["scores"], row["native_points"], row["target"],
                               timeout=row["timeout"]) for row in rows]
        if [row["target"] for row in rows] != roster["case_targets"]:
            raise ValueError(f"Results use different targets from the roster: {path}")
        return exam, {"games": len(rows), "points": [100 * mean(credits)], "margin_points": None,
                      "schedule_sha256": schedule_digest(roster)}

    seeds = roster["seeds"]
    groups = defaultdict(list)
    for row in rows:
        order = row["order"]
        if sorted(order) != list(range(seats)) or len(row["scores"]) != seats:
            raise ValueError(f"Invalid seat result: {path}")
        scores = tuple(row["scores"][order.index(i)] for i in range(seats))
        groups[row["seed"]].append((tuple(order), scores, row["timeout"]))
    permutations = set(itertools.permutations(range(seats)))
    if (len(set(seeds)) != len(seeds) or set(seeds) != set(groups)
            or any(len(matches) != len(permutations) or {row[0] for row in matches} != permutations
                   for matches in groups.values())):
        raise ValueError(f"Incomplete seat-balanced series: {path}")

    points = [100 * mean(mean(score(scores, i) for _, scores, _ in matches)
                         for matches in groups.values()) for i in range(tested)]
    result = {"games": len(rows), "points": points, "margin_points": None,
              "schedule_sha256": schedule_digest(roster)}
    calibration = scales.get(exam)
    if track == "one" or calibration is None:
        return exam, result
    if calibration["revision"] != roster["revision"]:
        raise ValueError(f"Margin calibration is for another referee revision: {exam}")
    usable = [matches for matches in groups.values()
              if all(not timeout and min(scores) >= 0 for _, scores, timeout in matches)]
    result["margin_seeds"] = len(usable)
    if usable:
        def compare(i, j, transform):
            return mean(mean(transform(scores[i] - scores[j]) for _, scores, _ in matches)
                        for matches in usable)

        scale = calibration["scale"]
        result["native_mean_gaps"] = [
            [None if i == j else compare(i, j, lambda gap: gap) for j in range(seats)]
            for i in range(seats)
        ]
        result["margin_points"] = [
            mean(compare(i, j, lambda gap: margin_score(gap, scale))
                 for j in range(seats) if i != j)
            for i in range(seats)
        ]
    return exam, result


def make_report(track, entrants, paths, margin_file=None):
    catalog = json.loads((GAME / "tracks.json").read_text())[track]
    if len(entrants) != catalog["tested_seats"] or len(set(entrants)) != len(entrants):
        raise ValueError("Supply distinct entrant labels in the shared arena entrant order")
    scales, calibration_sha256 = load_scales(margin_file)
    exams = {}
    for path in paths:
        exam, result = summarize_series(path, track, catalog, scales)
        if exam in exams:
            raise ValueError(f"Multiple series for {exam}")
        exams[exam] = result
    complete = set(exams) == set(catalog["games"])
    margins = [exam["margin_points"] for exam in exams.values() if exam["margin_points"] is not None]
    return {
        "schema": "codingame-score-report/1.0",
        "track": track,
        "entrants": entrants,
        "exam_results": exams,
        "missing_exams": [exam for exam in catalog["games"] if exam not in exams],
        "points": [mean(exam["points"][i] for exam in exams.values()) for i in range(len(entrants))]
        if complete else None,
        "margin_points": [mean(exam[i] for exam in margins) for i in range(len(entrants))] if margins else None,
        "margin_exam_count": len(margins),
        "margin_calibration_sha256": calibration_sha256,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--track", required=True, choices=("one", "two", "three"))
    parser.add_argument("--entrant", action="append", required=True, help="Label in the shared arena entrant order")
    parser.add_argument("--margin-calibration", type=Path)
    parser.add_argument("series", type=Path, nargs="+")
    args = parser.parse_args()
    try:
        result = make_report(args.track, args.entrant, args.series, args.margin_calibration)
    except (ValueError, OSError, KeyError, TypeError) as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
