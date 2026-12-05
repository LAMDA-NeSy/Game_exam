"""Validate the public, versioned CodinGame submission suites."""
import json
from pathlib import Path

BENCHMARK = "codingame"
SUITE_SCHEMA = "codingame-suite/1.0"
GAME = Path(__file__).parent


def validate(suite):
    if set(suite) != {"schema_version", "name", "version", "track", "scoring", "tasks"}:
        raise ValueError("Unexpected CodinGame suite fields")
    tracks = json.loads((GAME / "tracks.json").read_text())
    track = suite["track"]
    if type(track) is not str or track not in tracks:
        raise ValueError("Unknown CodinGame track")
    if (suite["schema_version"], suite["name"], suite["version"], suite["scoring"]) != (
        SUITE_SCHEMA, f"codingame-{track}", "1.4.0" if track == "one" else "1.3.0", "native-seat-credit/1.0"
    ):
        raise ValueError("Unsupported CodinGame suite identity or scoring")
    exams = json.loads((GAME / "exams.json").read_text())
    games = tracks[track]["games"]
    expected = [{"name": f"codingame-{exam}-practice", "benchmark": BENCHMARK, "family": exam}
                for exam in games]
    if suite["tasks"] != expected or any(exam not in exams for exam in games):
        raise ValueError("CodinGame suite differs from its frozen exam catalog")
    return suite
