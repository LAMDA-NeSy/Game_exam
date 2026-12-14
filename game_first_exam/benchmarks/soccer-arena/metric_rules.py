import math


def validate_leg(leg, seed, side, hashes, *, repeat=None, live=False):
    home = int(side == "away")
    numbers = [*leg["xg"], leg["xgd"], leg["sim_seconds"], leg["elapsed_s"]]
    if (leg["schema"] != "soccer-arena-leg/1.0" or leg["mode"] != ("live" if live else "official")
            or leg["seed"] != seed or leg["side"] != side or leg.get("repeat") != repeat
            or leg["half_length_s"] != 300
            or leg["source_sha256"] != hashes or (not live and leg["versions"] != [1, 1])
            or len(leg["score"]) != 2 or len(leg["shots"]) != 2 or len(leg["xg"]) != 2
            or any(type(n) is not int or n < 0 for n in [*leg["score"], *leg["shots"]])
            or any(not math.isfinite(n) for n in numbers) or min(leg["xg"]) < 0
            or leg["xgd"] != leg["xg"][home] - leg["xg"][1 - home]):
        raise ValueError("invalid match evidence or inconsistent source/side binding")
    if live:
        seat = int(side == "away")
        histories = leg["version_history"]
        if (len(histories) != 2 or len(histories[seat]) != leg["versions"][seat]
                or len(histories[1 - seat]) != 1 or leg["versions"][1 - seat] != 1
                or [history[0]["source_sha256"] for history in histories] != hashes):
            raise ValueError("live strategy or opponent changed outside its permitted seat")
    if leg["reason"] == "fulltime":
        if leg["ticks"] < 36000 or leg["elapsed_s"] < 600 or leg["policy_failures"]:
            raise ValueError("full-time match violates native timing or failure rules")
    elif leg["reason"] != "policy_failure" or not leg["policy_failures"]:
        raise ValueError("match did not complete and has no attributable policy failure")
