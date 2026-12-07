from ale_schema import FIELDS, METRICS, PROFILES, REDUCERS, SCHEMA_VERSION, validate_flavor

BENCHMARK = "breakout"
ENV_ID = "ALE/Breakout-v5"
TASKS = {"volley": (0, 0, 65), "tunnel": (0, 0, 120), "expert-paddle": (12, 1, 160)}
ACTIONS = {"NOOP", "FIRE", "LEFT", "RIGHT"}


def validate(instance):
    validate_flavor(instance, ENV_ID, TASKS, ACTIONS)
