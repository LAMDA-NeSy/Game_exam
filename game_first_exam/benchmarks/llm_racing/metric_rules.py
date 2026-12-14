"""Only all-valid events have a championship time."""
import math


def timed(row):
    lap = row["lap"]
    seconds = row["lapTime"]
    if seconds is None:
        return False
    if (row["status"] != "FINISHED" or not lap or lap["valid"] is not True
            or type(seconds) not in (int, float) or not math.isfinite(seconds)
            or seconds <= 0 or lap["time"] != seconds):
        raise ValueError("inconsistent native lap")
    return True


def score(rows):
    times = [r["lapTime"] for r in rows if timed(r)]
    return {"valid_track_count": len(times),
            "official_total_s": sum(times) if rows and len(times) == len(rows) else None}
