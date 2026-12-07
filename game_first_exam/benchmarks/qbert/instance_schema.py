from ale_schema import FIELDS, METRICS, PROFILES, REDUCERS, SCHEMA_VERSION, validate_flavor

BENCHMARK = "qbert"
ENV_ID = "ALE/Qbert-v5"
TASKS = {"pyramid": (0, 0, 7000), "board-clear": (0, 0, 4000), "expert-hops": (0, 1, 3800)}
ACTIONS = {"NOOP", "FIRE", "UP", "RIGHT", "LEFT", "DOWN"}


def validate(instance):
    validate_flavor(instance, ENV_ID, TASKS, ACTIONS)
