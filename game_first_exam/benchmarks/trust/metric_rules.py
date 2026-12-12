"""Public fixtures and independent checks of native matches and policy commitments."""


def match(opponent, score, mutual, mine=(), theirs=()):
    return {"opponent": opponent, "min_score": score, "min_mutual": mutual,
            "flip_you": list(mine), "flip_rival": list(theirs)}


# Match length, policy memory in rounds (zero means direct play), opponents.
SCENARIOS = {
    "accord": (8, 0, [match("tft", 17, 7)]),
    "repair": (12, 0, [match("prober", 20, 8, (), (7,))]),
    "league": (14, 1, [
        match("tft", 26, 13), match("all_d", -1, 0),
        match("prober", 24, 11), match("tf2t", 26, 12),
    ]),
    "noise": (16, 2, [
        match("tft", 24, 12, (4,), (12,)),
        match("all_d", 1, 0, (), (6,)),
        match("prober", 28, 11, (9,), (11,)),
        match("pavlov", 22, 8, (7,), (13,)),
        match("tf2t", 27, 7, (6, 12), (8,)),
    ]),
    "summit": (24, 3, [
        match("tft", 32, 14, (3, 8, 19), (6, 14)),
        match("all_d", 1, 1, (7,), (3, 15)),
        match("prober", 32, 13, (6, 14), (10, 17)),
        match("pavlov", 36, 10, (4, 12, 16), (6, 11, 17)),
        match("tf2t", 40, 10, (5, 17), (9, 19)),
        match("tft", 36, 17, (7, 10), (5, 8, 13, 16)),
        match("prober", 34, 10, (9, 13, 14), (4, 10, 16)),
    ]),
}


def meets_goal(family, matches):
    rounds, _, fixtures = SCENARIOS[family]
    if family == "repair" and matches[0]["history"][6:9] != ["CD", "CC", "CC"]:
        return False
    return all(len(m["history"]) == rounds and m["score"] >= f["min_score"]
               and m["mutual"] >= f["min_mutual"] for m, f in zip(matches, fixtures, strict=True))


def validate_metrics(final, instance):
    family = instance["family"]
    rounds, memory, fixtures = SCENARIOS[family]
    m = final["metrics"]
    played = m["completed_rounds"]
    if (m["family"] != family or m["tick"] != final["steps"] or type(played) is not int
            or not 0 <= played <= rounds or len(m["matches"]) != len(fixtures)):
        raise ValueError("Bad episode identity, match count or timing")
    policy = m["policy"]
    if not isinstance(policy, dict) or set(policy.values()) - {"C", "D"}:
        raise ValueError("Bad policy")
    used = set()
    pending = []
    for match_data, fixture in zip(m["matches"], fixtures):
        history = match_data["history"]
        if len(history) != played or set(history) - {"CC", "CD", "DC", "DD"}:
            raise ValueError("Bad native history")
        if memory:
            for i, pair in enumerate(history):
                key = "".join(history[max(0, i - memory):i]) or "start"
                used.add(key)
                intended = policy[key]
                if (intended != pair[0]) != (i + 1 in fixture["flip_you"]):
                    raise ValueError("Move inconsistent with locked policy")
            key = "".join(history[-memory:]) or "start"
            if key not in used and key not in pending:
                pending.append(key)
        score = sum({"CC": 2, "CD": -1, "DC": 3, "DD": 0}[p] for p in history)
        other = sum({"CC": 2, "CD": 3, "DC": -1, "DD": 0}[p] for p in history)
        if (match_data["score"], match_data["rival_score"], match_data["mutual"]) != (
                score, other, history.count("CC")):
            raise ValueError("Payoffs inconsistent with realized moves")
    if memory:
        pending = [k for k in pending if k not in used]
        extra = len(policy) - len(used)
        if (m["tick"] != len(policy) or (played == rounds and extra != 0)
                or (played < rounds and (extra >= len(pending)
                                         or set(policy) != used.union(pending[:extra])))):
            raise ValueError("Policy size or order inconsistent with the matches")
    elif policy or m["tick"] != played:
        raise ValueError("Bad direct play record")
    won = meets_goal(family, m["matches"])
    complete = played == rounds
    if (m["status"] != ("WIN" if won else "LOSS" if complete else "PLAY")
            or final["terminated"] != complete or final["truncated"]
            or m["win"] != int(won) or final["success"] != won or final["return"] != int(won)):
        raise ValueError("Final outcome disagrees with the match objectives")
