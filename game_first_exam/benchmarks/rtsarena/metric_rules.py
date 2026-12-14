"""Fixed denominators. One win in either tier is 1/12 of the Solo score."""

BOARD = (391337, 967579, 924243, 393111, 897527, 298267, 994074, 847972)
STYLES = ("rush", "boom", "turtle", "towers")
SOLO = [(s, p, "idle") for s in BOARD[:2] for p in (1, 2)] + [
    (s, i % 2 + 1, STYLES[i // 2]) for i, s in enumerate(BOARD)
]
PAIRS = [(s, p, None) for s in BOARD for p in (1, 2)]


def score(rows, paired=False):
    if [(r["seed"], r["seat"], r["bot"]) for r in rows] != (PAIRS if paired else SOLO):
        raise ValueError("schedule incomplete, reordered or duplicated")
    wins = []
    for r in rows:
        faults = set(r["faults"])
        if faults:
            if (
                not faults <= ({1, 2} if paired else {r["seat"]})
                or r["end"] != "technical"
            ):
                raise ValueError("bad fault")
            winner = next(iter({1, 2} - faults), None)
        else:
            if (
                r["source"] != "resim"
                or type(r["hash"]) is not int
                or type(r["ticks"]) is not int
                or not 0 <= r["ticks"] <= 15000
                or (r["ticks"] == 0 and r["end"] != "resign")
                or r["end"] not in {"destroyed", "resign", "mutual", "cutoff"}
            ):
                raise ValueError("bad replay")
            if r["end"] == "cutoff" and r["ticks"] != 15000:
                raise ValueError("early stop")
            winner = r["winner"]
            decisive = r["end"] == "destroyed" or (paired and r["end"] == "resign")
            if (winner in (1, 2)) != decisive or (
                not paired and (r["outcome"] == "win") != (winner == r["seat"])
            ):
                raise ValueError("inconsistent outcome")
        if winner != r["winner"]:
            raise ValueError("bad forfeit")
        wins.append(
            "double_fault"
            if len(faults) == 2
            else "draw"
            if not winner
            else "A"
            if winner == r["seat"]
            else "B"
        )
    if paired:
        a, b = wins.count("A"), wins.count("B")
        return dict(
            a_wins=a,
            b_wins=b,
            draws=wins.count("draw"),
            double_faults=wins.count("double_fault"),
            winner="A" if a > b else "B" if b > a else "tie",
        )
    low, high = wins[:4].count("A"), wins[4:].count("A")
    return dict(
        l0_wins=low,
        l3_wins=high,
        l0_rate=low / 4,
        l3_rate=high / 8,
        weighted_win_rate=(low + high) / 12,
        technical_losses=sum(bool(r["faults"]) for r in rows),
    )
