"""Score the town panel and independently check the census against its households."""

TARGETS = {
    "settlers": dict(residents=36, food=10),
    "smokehouse": dict(residents=36, food=9, made=dict(fish=10, smoked=6)),
    "industry": dict(residents=64, food=15, approval=25,
                     made=dict(fish=10, wood=8, planks=7, stone=5)),
    "provisions": dict(residents=72, bread=10, approval=30,
                       made=dict(fish=10, wheat=12, flour=7, bread=12, wool=8, cloth=6)),
    "village": dict(rank=1, orders=1, residents=72, citizens=24, approval=30,
                    bread=10, cloth=8, faith=10, made=dict(wheat=10, flour=7, bread=12, wool=8, cloth=7)),
}
GOODS = {"wood", "planks", "stone", "ore", "tools", "fish", "smoked", "wheat", "flour",
         "bread", "wool", "cloth", "furniture"}
NEEDS = ("food", "bread", "cloth", "faith", "furniture")


def progress(state):
    c = state["census"]
    return {"residents": c["settlers"] + c["citizens"], "citizens": c["citizens"],
            **{key: c[key] for key in NEEDS},
            **{key: state[key] for key in ("approval", "rank", "orders", "made")}}


def qualifies(state, family):
    goal = TARGETS[family]
    totals = progress(state)
    if state["state"] != "playing" or state["coins"] < 0:
        return False
    if "made" in goal and state["seconds"] < 60:
        return False
    return (all(totals[k] >= n for k, n in goal.items() if k != "made")
            and all(totals["made"][k] >= n for k, n in goal.get("made", {}).items()))


def integer(value, lo=0, hi=None):
    if type(value) is not int or value < lo or (hi is not None and value > hi):
        raise ValueError("Out of range town counter")


def check_census(rows, census):
    if type(rows) is not list or len(rows) > 4096:
        raise ValueError("Malformed household list")
    seen = set()
    totals = dict.fromkeys(("homes", "settlers", "citizens", "burghers", *NEEDS), 0)
    for item in rows:
        if type(item) is not list or len(item) != 6:
            raise ValueError("Malformed household")
        x, y, symbol, people, needs, appeal = item
        integer(x, 0, 63)
        integer(y, 0, 63)
        integer(appeal, -10000)
        if (x, y) in seen or symbol not in ("1", "2", "3", "h", "x"):
            raise ValueError("Duplicate or unknown home")
        seen.add((x, y))
        if (type(needs) is not str or len(needs) != 5 or
                any(n not in ("-", letter) for n, letter in zip(needs, "FBCRT"))):
            raise ValueError("Unknown household needs")
        if symbol in ("h", "x"):
            integer(people, 0, 0)
            continue
        integer(people, 0, 4 * int(symbol))
        totals["homes"] += 1
        totals["settlers" if symbol == "1" else "citizens"] += people
        if symbol == "3":
            totals["burghers"] += people
        for key, n in zip(NEEDS, needs):
            totals[key] += int(n != "-")
    for value in census.values():
        integer(value)
    if any(census[k] != v for k, v in totals.items()):
        raise ValueError("Census disagrees with houses")


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    if m["family"] != family:
        raise ValueError("Wrong charter objective")
    integer(m["win"], 0, 1)
    integer(m["approval"], -100, 100)
    integer(m["coins"], -10**9)
    seconds = m["seconds"]
    integer(seconds)
    lost = m["state"] == "lost"
    if (m["state"] not in ("playing", "lost")
            or m["reason"] not in (("bankrupt", "revolt", "abandoned", "dismissed") if lost else ("none",))
            or not 0 <= final["steps"] * 10 - seconds <= (9 if lost else 0)):
        raise ValueError("Inconsistent game clock or fate")
    integer(m["rank"], 0, min(3, seconds // 120))
    integer(m["orders"], 0, seconds // 270)
    check_census(m["houses"], m["census"])
    made = m["made"]
    if seconds < 30:
        if made is not None:
            raise ValueError("Premature production report")
    else:
        if type(made) is not dict or set(made) != GOODS:
            raise ValueError("Incomplete production report")
        for value in made.values():
            integer(value)
        if seconds >= 60 and made["bread"] % 2:
            raise ValueError("Bread is produced in pairs")
    won = qualifies(m, family)
    if (m["win"] != int(won) or final["return"] != int(won) or final["success"] != won
            or final["terminated"] != (won or lost) or final["truncated"]):
        raise ValueError("Inconsistent town verdict")
