# Map numbers are zero-based in the published level list (0 through 2 are tutorials).
LEVELS = {
    "parcel": (3,), "pair": (5,), "stairs": (19,), "rows": (6,),
    "shelves": (8,), "cluster": (7,), "square": (9,), "circuit": (10,),
    "tower": (20,), "fullsquare": (11,), "corridor": (4, 14, 15),
    "race": (22,), "detour": (18,), "spiral": (16, 17), "loop": (12, 13),
    "clock": (21,), "crazy": (23,),
}

# Per-map maxima: source symbols, native interpreter ticks, loop openers.
LIMITS = {
    3: (15, 14, 0), 4: (10, 12, 0), 5: (10, 20, 1), 6: (16, 27, 1),
    7: (12, 48, 1), 8: (11, 32, 1), 9: (12, 45, 1), 10: (13, 52, 1),
    11: (19, 76, 1), 12: (15, 60, 1), 13: (37, 107, 4), 14: (17, 31, 2),
    15: (30, 72, 4), 16: (34, 52, 2), 17: (35, 52, 3), 18: (48, 60, 2),
    19: (8, 26, 1), 20: (42, 60, 2), 21: (18, 144, 2), 22: (43, 88, 4),
    23: (219, 287, 7),
}
TARGETS = {
    3: 1, 4: 1, 5: 2, 6: 3, 7: 4, 8: 5, 9: 4, 10: 4, 11: 12, 12: 4,
    13: 4, 14: 1, 15: 1, 16: 2, 17: 2, 18: 3, 19: 1, 20: 5, 21: 12,
    22: 4, 23: 20,
}
SYMBOLS = "<>_,.23456789)"


def ticks(program):
    """Derive full execution cost without unrolling loops. None denotes a syntax error."""
    total, stack = 0, []
    for token in program:
        if token in "23456789":
            stack.append((total, int(token)))
            total = 0
        elif token == ")":
            if not stack:
                return None
            previous, count = stack.pop()
            total = previous + count * (total + 2)
        else:
            total += 1
    return None if stack else total


def fits(level, program, executed):
    size, cost, loops = LIMITS[level]
    return (len(program) <= size and executed <= cost
            and sum(c.isdigit() for c in program) <= loops)


def valid_code(text):
    return type(text) is str and all(c in SYMBOLS for c in text)


def validate_metrics(final, instance):
    m = final["metrics"]
    family = instance["family"]
    levels = LEVELS[family]
    runs = m["runs"]
    queue = m["queue"]
    if (m["family"] != family or type(m["win"]) is not int or not valid_code(queue)
            or type(runs) is not list or len(runs) > len(levels)):
        raise ValueError("Invalid execution summary")
    steps = len(queue)
    passed = 0
    for level, record in zip(levels, runs):
        program = record["program"]
        grid = record["grid"]
        count = record["executed"]
        crashed = record["crashed"]
        if (type(record["level"]) is not int or record["level"] != level
                or type(count) is not int or not 0 <= count <= 1024
                or type(crashed) is not bool or not valid_code(program)
                or type(grid) is not list or not grid
                or not all(type(row) is str and row and len(row) == len(grid[0])
                           and all(c in "_FGabcdeABCDE" for c in row) for row in grid)):
            raise ValueError("Invalid map evidence")
        steps += len(program) + 1
        board = "".join(grid)
        pending = sum(c in "ABCDE" for c in board)
        delivered = board.count("G")
        expected = ticks(program)
        if (pending + delivered != TARGETS[level] or 2 * delivered > count
                or (not crashed and count != expected)
                or (crashed and expected is None and count != 0)
                or (crashed and expected is not None and not 1 <= count <= expected)):
            raise ValueError("Inconsistent execution cost or delivery count")
        if not crashed and not pending and fits(level, program, count):
            passed += 1
        elif passed + 1 != len(runs):
            raise ValueError("Execution continued after a failed map")
    won = passed == len(levels)
    ended = won or passed < len(runs)
    if (steps != final["steps"] or (ended and queue) or passed != m["cleared"]
            or type(m["cleared"]) is not int or m["win"] != int(won)
            or final["success"] != won or final["return"] != int(won)
            or final["terminated"] != ended or final["truncated"]):
        raise ValueError("Inconsistent program or episode summary")
