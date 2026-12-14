"""Audit native outcomes and the optional dispatch schedule in sealed evidence."""
from typing import NamedTuple


# Random stream, native level and required score.
TARGETS = {
    "inbound": (46, 1, 60),
    "parcel": (92, 2, 150),
    "queue": (138, 3, 240),
    "customs": (184, 4, 320),
    "freight": (230, 5, 400),
    "transfer": (276, 6, 480),
    "rush": (322, 7, 560),
    "terminal": (368, 8, 640),
    "warehouse": (414, 9, 720),
    "nightshift": (460, 9, 720),
    "airbridge": (506, 9, 720),
    "lastcall": (552, 9, 720),
}


class Shift(NamedTuple):
    switch_limit: int
    gaps: tuple
    closures: tuple
    racks: str
    docks: str
    windows: tuple


# The two strings pin each native manifest by rack number and dock initial.
# Windows and closures are inclusive, indexed by the 1-based action clock.
SHIFTS = {
    "queue": Shift(
        8, (0, 0, 0), (),
        "123533052415", "ifififfgfgfg",
        (
            (1, 36), (1, 36), (1, 36), (1, 36), (1, 36), (1, 36), (1, 36),
            (1, 36), (1, 36), (1, 36), (1, 36), (1, 36),
        ),
    ),
    "customs": Shift(
        9, (0, 0, 0), (),
        "3135045440514045", "iifgffgggiiiggig",
        (
            (1, 10), (1, 11), (1, 18), (1, 22), (1, 19), (1, 26), (1, 26),
            (1, 36), (1, 30), (1, 33), (1, 43), (1, 43), (1, 40), (2, 45),
            (6, 45), (3, 45),
        ),
    ),
    "freight": Shift(
        12, (4, 4, 4), (),
        "23245444041523051122", "fggigfigigiififigfff",
        (
            (1, 15), (1, 13), (1, 19), (1, 19), (1, 20), (1, 30), (1, 25),
            (5, 34), (6, 35), (6, 35), (10, 39), (10, 39), (15, 44), (19, 48),
            (19, 48), (22, 51), (31, 57), (29, 57), (36, 57), (31, 57),
        ),
    ),
    "transfer": Shift(
        13, (5, 5, 5), (),
        "133205522415250340504045", "fgfggfgiififggfgfifffifi",
        (
            (1, 10), (1, 12), (1, 14), (1, 19), (1, 23), (4, 28), (7, 31),
            (3, 27), (6, 30), (14, 38), (15, 39), (18, 42), (20, 44), (26, 50),
            (29, 53), (29, 53), (37, 61), (34, 58), (41, 65), (38, 62), (40, 64),
            (51, 70), (53, 70), (48, 70),
        ),
    ),
    "rush": Shift(
        16, (5, 5, 5), (),
        "4142225342015005315051453140", "figfgfggggfiiifgigfififiigii",
        (
            (1, 10), (1, 14), (1, 17), (1, 17), (3, 25), (1, 23), (9, 31),
            (8, 30), (9, 31), (16, 38), (16, 38), (21, 43), (23, 45), (23, 45),
            (25, 47), (30, 52), (35, 57), (35, 57), (37, 59), (43, 65), (43, 65),
            (49, 71), (53, 75), (53, 75), (54, 76), (59, 78), (64, 78), (61, 78),
        ),
    ),
    "terminal": Shift(
        17, (6, 5, 5), (),
        "20453532135112401425001354323251", "ggiiigfiigfggggiigiifggfifiiiigi",
        (
            (1, 9), (1, 15), (1, 14), (2, 23), (4, 25), (3, 24), (10, 31),
            (7, 28), (14, 35), (19, 40), (19, 40), (23, 44), (27, 48), (27, 48),
            (30, 51), (32, 53), (33, 54), (40, 61), (41, 62), (43, 64), (47, 68),
            (49, 70), (57, 78), (57, 78), (58, 79), (63, 84), (68, 89), (69, 90),
            (69, 90), (73, 92), (75, 92), (81, 92),
        ),
    ),
    "warehouse": Shift(
        23, (6, 6, 6), (),
        "052245330251443401143352431052120510", "ggfiiggffiigggiigiggfgfifggfgiffffif",
        (
            (1, 12), (1, 17), (1, 14), (1, 19), (2, 21), (9, 28), (10, 29),
            (11, 30), (16, 35), (18, 37), (20, 39), (21, 40), (28, 47), (28, 47),
            (32, 51), (33, 52), (35, 54), (42, 61), (43, 62), (47, 66), (49, 68),
            (55, 74), (58, 77), (56, 75), (61, 80), (60, 79), (63, 82), (68, 87),
            (71, 90), (77, 96), (78, 97), (77, 96), (86, 105), (84, 103), (88, 107),
            (91, 108),
        ),
    ),
    "nightshift": Shift(
        22, (6, 6, 5), (("italy", 32, 35), ("germany", 67, 71)),
        "133004554412003355025412145221043312", "fgiiiiggigifgfgigiiigiifgiggiiifgiig",
        (
            (1, 13), (1, 13), (1, 16), (3, 21), (5, 23), (8, 26), (13, 31),
            (16, 34), (16, 34), (17, 35), (21, 39), (25, 43), (26, 44), (32, 50),
            (35, 53), (36, 54), (38, 56), (42, 60), (45, 63), (49, 67), (54, 72),
            (57, 75), (58, 76), (58, 76), (66, 84), (67, 85), (68, 86), (73, 91),
            (78, 96), (82, 100), (83, 101), (82, 100), (89, 104), (89, 104), (94, 104),
            (97, 104),
        ),
    ),
    "airbridge": Shift(
        22, (7, 6, 6), (("germany", 12, 16), ("italy", 30, 35), ("france", 56, 62), ("germany", 76, 82)),
        "111032350522103232424451554003504413", "ifgfifigigggiffifgggiiiiifggiiggfggi",
        (
            (1, 11), (1, 16), (1, 13), (4, 22), (6, 24), (8, 26), (12, 30),
            (15, 33), (17, 35), (19, 37), (21, 39), (23, 41), (26, 44), (30, 48),
            (32, 50), (35, 53), (39, 57), (45, 63), (44, 62), (53, 71), (51, 69),
            (59, 77), (62, 80), (61, 79), (63, 81), (67, 85), (69, 87), (77, 95),
            (80, 98), (82, 100), (81, 99), (87, 105), (89, 107), (96, 107), (94, 107),
            (100, 107),
        ),
    ),
    "lastcall": Shift(
        24, (7, 5, 6), (("italy", 18, 24), ("germany", 31, 34), ("france", 49, 56), ("germany", 67, 70), ("italy", 71, 77), ("france", 97, 102)),
        "131220143452454520310420531203415053", "figgffigfgggggigiggifggigffgggiiiggi",
        (
            (1, 11), (1, 14), (1, 14), (3, 21), (6, 24), (5, 23), (13, 31),
            (11, 29), (18, 36), (19, 37), (22, 40), (26, 44), (29, 47), (30, 48),
            (38, 56), (36, 54), (44, 62), (48, 66), (49, 67), (49, 67), (56, 74),
            (55, 73), (59, 77), (68, 86), (68, 86), (72, 90), (74, 92), (79, 97),
            (81, 99), (81, 99), (89, 107), (92, 110), (91, 109), (96, 112), (99, 112),
            (100, 112),
        ),
    ),
}


def violation(shift, switches, deliveries):
    if switches > shift.switch_limit:
        return "rack limit"
    previous = {}
    for order, tick in deliveries:
        dock = shift.docks[order]
        start, stop = shift.windows[order]
        if not start <= tick <= stop:
            return "departure window"
        if dock in previous and tick - previous[dock] < shift.gaps["fgi".index(dock)]:
            return "dock spacing"
        if any(name[0] == dock and a <= tick <= b for name, a, b in shift.closures):
            return "dock closed"
        previous[dock] = tick
    return None


def qualifies(s, family):
    _, level, score = TARGETS[family]
    if s["done"] != 4 * level or s["score"] < score:
        return False
    return family not in SHIFTS or violation(SHIFTS[family], s["switches"], s["deliveries"]) is None


def after_dispatch(reachable, pickup, spare, switches):
    # A parcel stays in hand while changing racks. The rack at dispatch may
    # already be the next pickup rack. Track all feasible (rack, moves) pairs.
    result = set()
    for start, used in reachable:
        upper = min(spare, switches - used)
        for end in "012345":
            minimum = int(start != pickup) + int(pickup != end)
            for count in range(minimum, upper + 1):
                # Any rack can be focused directly. With six racks a longer
                # detour always exists except for a one-move round trip.
                if count == 1 and minimum == 0:
                    continue
                result.add((end, used + count))
    return result


def validate_schedule(shift, m, steps):
    log, switches = m["deliveries"], m["switches"]
    if type(switches) is not int or type(log) is not list or len(log) != m["done"]:
        raise ValueError("Invalid dispatch log")
    penalties = (20 * m["done"] - m["score"]) // 10
    if not 0 <= switches <= steps - 2 * len(log) - penalties:
        raise ValueError("Invalid rack or step accounting")
    remaining = list(range(m["total"]))
    reachable = {("0", 0)}
    last_tick = 0
    for entry in log:
        if type(entry) is not list or len(entry) != 2 or any(type(x) is not int for x in entry):
            raise ValueError("Invalid dispatch event")
        order, tick = entry
        if order not in remaining[:4]:
            raise ValueError("Unavailable order")
        remaining.remove(order)
        spare = tick - last_tick - 2  # Reserve one pick and one successful dock click.
        if spare < 0 or tick > steps:
            raise ValueError("Impossible dispatch time")
        reachable = after_dispatch(reachable, shift.racks[order], spare, switches)
        if not reachable:
            raise ValueError("Impossible rack itinerary")
        last_tick = tick

    # A wrong dock click needs a held parcel. Unused actions in completed
    # intervals can be spent after picking. Any further penalties after the
    # last dispatch require a fresh pick, including in a zero-delivery run.
    tail = steps - last_tick
    if tail and not remaining:
        raise ValueError("Actions after completion")
    for _, used in reachable:
        tail_free = tail - (switches - used)
        earlier_free = last_tick - 2 * len(log) - used
        if tail_free >= 0 and penalties <= earlier_free + max(0, tail_free - 1):
            return
    raise ValueError("Invalid rack or step accounting")


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    steps = final["steps"]
    if (m["family"] != family or type(m["win"]) is not int
            or any(type(m[k]) is not int for k in ("done", "total", "seconds", "score"))
            or m["total"] != 4 * TARGETS[family][1] or not 0 <= m["done"] <= m["total"]
            or m["done"] * 2 > steps or m["score"] > m["done"] * 20 or m["score"] % 10
            or m["seconds"] != 120 - steps + int(m["done"] == m["total"])):
        raise ValueError("Invalid dock outcome")
    if family in SHIFTS:
        validate_schedule(SHIFTS[family], m, steps)
    won = qualifies(m, family)
    if (m["win"] != int(won) or final["success"] != won or final["return"] != int(won)
            or final["truncated"]
            or final["terminated"] != (m["done"] == m["total"] or m["seconds"] == 0)):
        raise ValueError("Invalid dock verdict")
