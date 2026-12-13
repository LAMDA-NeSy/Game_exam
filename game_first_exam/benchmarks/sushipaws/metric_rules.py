"""Check the native clock, completed bites, scores, ranking and objective."""

TARGETS = {
    "snack": dict(eaten=5, best=0, score=0, golden=0, clean=False, final=False, rank=4),
    "chain": dict(eaten=7, best=3, score=0, golden=0, clean=False, final=False, rank=4),
    "podium": dict(eaten=30, best=2, score=3500, golden=0, clean=False, final=True, rank=2),
    "champion": dict(eaten=38, best=3, score=5000, golden=1, clean=False, final=True, rank=1),
    "perfect": dict(eaten=44, best=3, score=6400, golden=2, clean=True, final=True, rank=1),
}
VALUES = dict(Salmon=100, Tuna=150, Shrimp=120, Ikura=180, Maki=70, Tamago=60, Avocado=50,
              Golden=300, Wasabi=0, Catnip=0)


def qualifies(m, family):
    t = TARGETS[family]
    return (all(m[k] >= t[k] for k in ("eaten", "best", "score", "golden"))
            and m["rank"] <= t["rank"] and (not t["final"] or m["done"])
            and (not t["clean"] or not m["wasabiHits"]))


def check_bites(m):
    bites = m["bites"]
    if type(bites) is not list or len(bites) > 60:
        raise ValueError("Invalid bite log")
    last_tick = -22
    last_dish = None
    last_award = score = best = count = eaten = wasabi = golden = bonuses = 0
    for row in bites:
        if type(row) is not list or len(row) != 4:
            raise ValueError("Invalid bite record")
        tick, name, total, chain = row
        if (any(type(x) is not int or x < 0 for x in (tick, total, chain))
                or not last_tick + 75 <= tick <= m["ticks"] or tick % 15 != 8
                or type(name) is not str or name not in VALUES):
            raise ValueError("Invalid bite timing or dish")
        last_tick = tick
        base = VALUES[name]
        if name == "Wasabi":
            wasabi += 1
            last_dish = None
            count = 0
        elif name != "Catnip":
            eaten += 1
            golden += int(name == "Golden")
            can_chain = name == last_dish and tick - last_award <= 240
            if chain != (count + 1 if can_chain else 1):
                # Exactly four seconds can round to either side of the native timeout.
                if not (can_chain and chain == 1 and tick - last_award == 240):
                    raise ValueError("Inconsistent chain")
            count = chain
            best = max(count, best)
            last_award, last_dish = tick, name
        if name == "Wasabi" and chain:
            raise ValueError("Wasabi must break the chain")
        # Lucky Paw doubles awards before rounding. Golden Plate adds 500 independently.
        value = base * (1, 1.25, 1.5, 2, 2.5)[min(max(chain - 1, 0), 4)]
        pending = [total - score - int(value * factor + .5) for factor in (1, 2)]
        possible = [x // 500 for x in pending if x >= 0 and x % 500 == 0]
        if not possible:
            raise ValueError("Inconsistent points")
        bonuses += min(possible)
        score = total
    rest = m["score"] - score
    if (rest < 0 or rest % 500 or bonuses + rest // 500 > (m["ticks"] + 360) // 900
            or (eaten, best, golden, wasabi) != (m["eaten"], m["best"], m["golden"], m["wasabiHits"])):
        raise ValueError("Inconsistent plate totals")


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    for key in ("ticks", "score", "rank", "eaten", "best", "golden", "wasabiHits", "win"):
        if type(m[key]) is not int or m[key] < 0:
            raise ValueError("Invalid counter")
    if (m["family"] != family or m["ticks"] != min(4501, 15 * final["steps"])
            or m["done"] is not (m["ticks"] == 4501)):
        raise ValueError("Inconsistent game clock")
    scores = m["scores"]
    if (type(scores) is not list or len(scores) != 4
            or any(type(s) is not int or s < 0 for s in scores)
            or scores[0] != m["score"] or m["rank"] != 1 + sum(s > scores[0] for s in scores)):
        raise ValueError("Inconsistent standings")
    check_bites(m)
    won = qualifies(m, family)
    if (m["win"] != int(won) or final["success"] != won or final["return"] != int(won)
            or final["terminated"] != (won or m["done"]) or final["truncated"]):
        raise ValueError("Inconsistent Sushi Paws result")
