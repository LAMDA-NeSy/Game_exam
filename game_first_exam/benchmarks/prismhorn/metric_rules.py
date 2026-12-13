"""Check the first-wave clock, light awards, vigour and Prism purchases."""

from math import isfinite

TARGETS = {
    "sprout": dict(popped=1, killed=0, vigour=0.8),
    "orchard": dict(popped=4, killed=0, vigour=0.5),
    "sentinel": dict(popped=0, killed=4, vigour=0),
    "shepherd": dict(popped=8, killed=4, vigour=0.8),
    "spectrum": dict(popped=12, killed=7, vigour=0, bands=["SCRY", "FORGE"], POTENCY=1),
}
INITIAL = ["UNMAKE", "GROW", "CHILL"]
SLOTS = ["UNMAKE", "FORGE", "WAKE", "GROW", "CHILL", "SCRY", "MEND"]
UNLOCKS = ["SCRY", "FORGE", "WAKE", "MEND"]
PRICES = {"REACH": (26, 22), "POTENCY": (30, 26), "RADIANCE": (24, 20),
          "VIGOUR": (22, 18), "FLARE": (40, 40)}


def qualifies(m, family):
    target = TARGETS[family]
    if any(m[key] < target[key] for key in ("popped", "killed", "vigour")):
        return False
    if "bands" not in target:
        return True
    return (m["screen"] == "prism" and all(b in m["bands"] for b in target["bands"])
            and m["upgrades"]["POTENCY"] >= target["POTENCY"])


def check_shop(m, decisions):
    levels = m["upgrades"]
    if type(levels) is not dict or set(levels) != (set(PRICES) if m["screen"] == "prism" else set()):
        raise ValueError("Unexpected Prism upgrades")
    if type(m["bands"]) is not list:
        raise ValueError("Invalid band list")
    count = len(m["bands"]) - len(INITIAL)
    order = INITIAL + UNLOCKS[:count]
    if not 0 <= count <= 4 or m["bands"] != [band for band in SLOTS if band in order]:
        raise ValueError("Unexpected spectrum")
    spent = sum([55, 80, 115, 160][:count])
    for key, level in levels.items():
        if type(level) is not int or not 0 <= level <= (3 if key == "FLARE" else 5):
            raise ValueError("Invalid upgrade level")
        base, increment = PRICES[key]
        spent += sum(base + increment * k for k in range(level))
    if count + sum(levels.values()) > decisions:
        raise ValueError("Too many purchases")
    return spent


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    for key in ("ticks", "popped", "killed", "flare_ticks", "wave", "light", "win"):
        if type(m[key]) is not int or m[key] < 0:
            raise ValueError("Invalid native counter")
    # With 1/60 s floating-point updates the native wave clock crosses zero on tick 2101.
    steps = final["steps"]
    market = steps >= 141
    if (m["family"] != family or m["ticks"] != min(2101, steps * 15)
            or m["wave"] != 1 + int(market) or m["screen"] != ("prism" if market else "play")):
        raise ValueError("Unexpected wave or game clock")
    flare = m["flare_ticks"]
    if (flare > min(m["ticks"], 166) or (flare != 166 and flare % 15 > int(market))
            or type(m["vigour"]) not in (int, float)
            or not isfinite(m["vigour"]) or abs(m["vigour"] - (1 - flare * .34 / 60)) > .000001):
        raise ValueError("Unexpected vigour")
    spent = check_shop(m, max(0, steps - 141))
    if type(m["awards"]) is not list or len(m["awards"]) > min(steps, 141):
        raise ValueError("Invalid award log")
    previous = popped = killed = light = 0
    for row in m["awards"]:
        if type(row) is not list or len(row) != 4 or any(type(v) is not int or v < 0 for v in row):
            raise ValueError("Invalid award row")
        step, blooms, blights, payout = row
        bonus = 18 if step == 141 else 0
        rest = payout - blooms * 7 - bonus
        if (not previous < step <= min(steps, 141) or not payout or blooms > 5
                or not 6 * blights <= rest <= 10 * blights):
            raise ValueError("Inconsistent native payout")
        previous = step
        popped += blooms
        killed += blights
        light += payout
        if killed > min(13, max(0, 1 + (step * 15 - 120) // 149)):
            raise ValueError("More blights than spawns")
    if (market != (previous == 141) or m["popped"] != popped or m["killed"] != killed
            or m["light"] != light - spent):
        raise ValueError("Inconsistent wave totals")
    won = qualifies(m, family)
    if (m["win"] != int(won) or final["success"] != won or final["return"] != int(won)
            or final["terminated"] != won or final["truncated"]):
        raise ValueError("Inconsistent PRISMHORN result")
