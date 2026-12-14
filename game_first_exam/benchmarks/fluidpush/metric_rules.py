# Board number, final maximum gap and minimum count.
TARGETS = {'bay': (1, 203, 185),
 'arc': (3, 238, 180),
 'strait': (4, 187, 190),
 'shoal': (11, 123, 420),
 'cove': (7, 148, 160),
 'reef': (12, 185, 99),
 'glade': (6, 186, 55),
 'delta': (8, 156, 37),
 'sound': (9, 148, 38),
 'harbor': (10, 131, 103),
 'inlet': (2, 189, 391),
 'rapids': (5, 210, 438)}

# Each check gives the decision number, maximum gap, minimum count and inclusive x and y bounds.
CHECKS = {'shoal': [(6, 126, 420, 119, 125, 124, 132), (8, 123, 420, 117, 122, 126, 131)],
 'cove': [(6, 160, 160, 98, 105, 98, 105),
          (8, 152, 160, 103, 109, 103, 109),
          (9, 148, 160, 108, 112, 108, 112)],
 'reef': [(6, 189, 99, 32, 38, 214, 220),
          (8, 187, 99, 35, 41, 211, 217),
          (10, 185, 99, 40, 44, 208, 213)],
 'glade': [(4, 196, 55, 172, 179, 147, 154),
           (8, 193, 55, 174, 181, 138, 145),
           (12, 186, 55, 178, 182, 127, 131)],
 'delta': [(5, 187, 37, 180, 187, 133, 140),
           (9, 174, 37, 168, 175, 140, 147),
           (13, 156, 37, 156, 160, 150, 154)],
 'sound': [(4, 179, 38, 120, 127, 170, 176),
           (9, 165, 38, 111, 118, 157, 164),
           (14, 148, 38, 104, 108, 144, 148)],
 'harbor': [(4, 162, 103, 100, 107, 99, 106),
            (9, 148, 103, 104, 111, 107, 114),
            (14, 131, 103, 111, 115, 116, 120)],
 'inlet': [(5, 194, 391, 86, 92, 163, 169),
           (10, 194, 391, 87, 93, 162, 168),
           (13, 191, 391, 87, 93, 162, 169),
           (16, 189, 391, 87, 90, 166, 169)],
 'rapids': [(7, 214, 292, 79, 88, 28, 34),
            (10, 213, 430, 92, 100, 28, 34),
            (13, 212, 430, 96, 104, 28, 34),
            (15, 210, 438, 103, 107, 29, 33)]}


def next_checkpoint(family, step):
    return next((list(gate) for gate in CHECKS.get(family, ()) if gate[0] > step), None)


def failed(s, family):
    if family not in CHECKS:
        return False
    gates = CHECKS[family]
    samples = s["samples"]
    if any(row[1] < gates[0][2] for row in samples):
        return True
    for step, gap, count, left, right, bottom, top in gates:
        if len(samples) >= step:
            distance, size, x, y = samples[step-1]
            if distance > gap or size < count or not (left <= x <= right and bottom <= y <= top):
                return True
    return False


def qualifies(s, family):
    if family in CHECKS:
        return len(s["samples"]) == CHECKS[family][-1][0] and not failed(s, family)
    _, gap, count = TARGETS[family]
    return s["count"] >= count and s["gap"] <= gap


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    if (m["family"] != family or type(m["win"]) is not int
            or type(m["center"]) is not list or len(m["center"]) != 2
            or any(type(q) is not int or not 0 <= q <= 255 for q in m["center"])
            or type(m["count"]) is not int or not 0 <= m["count"] <= 65536
            or type(m["gap"]) is not int or not 0 <= m["gap"] <= 400
            or type(m["end"]) is not bool or type(m["won"]) is not bool
            or (not m["count"] and not m["end"]) or (m["won"] and not m["end"])):
        raise ValueError("Invalid flow result")
    if family in CHECKS:
        samples = m["samples"]
        if (type(samples) is not list or len(samples) != final["steps"]
                or len(samples) > CHECKS[family][-1][0]
                or any(type(row) is not list or len(row) != 4 or
                       any(type(v) is not int or not 0 <= v <= cap
                           for v, cap in zip(row, (400, 65536, 255, 255))) for row in samples)
                or (samples and samples[-1] != [m["gap"], m["count"], *m["center"]])
                or failed({"samples": samples[:-1]}, family)):
            raise ValueError("Invalid checkpoint history")
    won = qualifies(m, family)
    if (m["win"] != int(won) or final["success"] != won or final["return"] != int(won)
            or final["truncated"] or final["terminated"] != (won or failed(m, family) or m["end"])):
        raise ValueError("Inconsistent flow score")
