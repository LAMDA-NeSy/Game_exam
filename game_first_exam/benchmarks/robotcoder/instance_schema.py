BENCHMARK = "robotcoder"
SCHEMA_VERSION = "1.0.0"
FIELDS = set()
PROFILES = {"native-state-v1"}
METRICS = {"win"}
REDUCERS = {("family_macro", "1.0.0")}
SCENARIOS = {'parcel': (42, 20), 'pair': (42, 22), 'stairs': (42, 25), 'corridor': (42, 26), 'rows': (42, 29), 'cluster': (42, 30), 'shelves': (42, 29), 'square': (42, 36), 'loop': (42, 39), 'spiral': (42, 40), 'circuit': (42, 45), 'tower': (42, 47), 'race': (42, 52), 'detour': (42, 54)}


def validate(value):
    family = value["family"]
    if family not in SCENARIOS or value["env_id"] != BENCHMARK + "-" + family:
        raise ValueError("Unknown scenario")
    if (value["seed"], value["max_steps"]) != SCENARIOS[family]:
        raise ValueError("Scenario seed or budget changed")
    if value["capabilities"] != {"images": False, "action_mode": "enum", "timing": "action-stepped",
                                  "native_truncation": False}:
        raise ValueError("Unexpected capabilities")
    if value["metric_spec"] != {"primary": "win", "reducer": "family_macro",
                                "reducer_version": "1.0.0", "success_label": "task_solved"}:
        raise ValueError("Unexpected scoring rules")
