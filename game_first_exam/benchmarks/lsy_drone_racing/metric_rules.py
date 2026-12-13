"""LSY qualification, timing and ranking. Practice is never scored."""
from fractions import Fraction

RACES = 20


def score(rows):
    if [r["race"] for r in rows] != list(range(1, RACES + 1)):
        raise ValueError("need exactly 20 ordered races")
    ticks = []
    for row in rows:
        n, count = row["steps"], row["gates"]
        if type(n) is not int or not 0 <= n <= 1500 or type(count) is not int or not 0 <= count <= min(n, 5):
            raise ValueError("invalid race evidence")
        status = row["status"]
        if status not in {"finished", "dnf", "controller_error", "timeout", "no_entry"}:
            raise ValueError("unknown race status")
        if status in {"finished", "dnf"} and ((count == 5) != (status == "finished") or
                not (row["terminated"] or row["truncated"] or row["stopped"])):
            raise ValueError("finish mismatch")
        if status == "finished":
            ticks.append(n - 1)
        if row["time_s"] != ((n - 1) / 50 if status == "finished" else None):
            raise ValueError("time mismatch")
    k = len(ticks)
    return dict(finishes=k, races=RACES, completion_rate=k / RACES, qualified=int(k >= 10),
                total_ticks=sum(ticks), mean_time_s=sum(ticks) / (50 * k) if k else None)


def rank_key(metrics):
    if metrics["qualified"]:
        return Fraction(metrics["total_ticks"], 50 * metrics["finishes"])
    return None
