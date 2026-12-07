from ale_schema import FIELDS, METRICS, PROFILES, REDUCERS, SCHEMA_VERSION, validate_flavor

BENCHMARK = "seaquest"
ENV_ID = "ALE/Seaquest-v5"
TASKS = {"patrol": (0, 0, 1500), "rescue": (0, 0, 1200), "expert-dive": (0, 1, 1100)}
DIRECTIONS = {"UP", "RIGHT", "LEFT", "DOWN", "UPRIGHT", "UPLEFT", "DOWNRIGHT", "DOWNLEFT"}
ACTIONS = {"NOOP", "FIRE"} | DIRECTIONS | {direction + "FIRE" for direction in DIRECTIONS}


def validate(instance):
    validate_flavor(instance, ENV_ID, TASKS, ACTIONS)
