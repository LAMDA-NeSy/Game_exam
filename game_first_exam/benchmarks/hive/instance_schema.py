from match_schema import FIELDS, METRICS, PROFILES, REDUCERS, validate_match

BENCHMARK = "hive"
SCHEMA_VERSION = "1.0.0"
OPPONENTS = {"surround": (0, 1), "defense": (0, 2), "planning": (0, 3)}


def validate(instance):
    validate_match(instance, BENCHMARK, OPPONENTS, {}, 250)
