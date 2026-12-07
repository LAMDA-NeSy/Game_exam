from match_schema import FIELDS, METRICS, PROFILES, REDUCERS, validate_match

BENCHMARK = "santorini"
SCHEMA_VERSION = "1.0.0"
OPPONENTS = {"towers": (0, 1), "counterplay": (1, 7), "lookahead": (1, 8)}


def validate(instance):
    validate_match(instance, BENCHMARK, OPPONENTS, {"santorinai": "1.3.3"}, 52)
