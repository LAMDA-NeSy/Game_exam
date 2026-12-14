BENCHMARK = "robotcoder"
SCHEMA_VERSION = "1.0.0"
FIELDS = set()
PROFILES = {"native-state-v1"}
METRICS = {"win"}
REDUCERS = {("family_macro", "1.0.0")}
SCENARIOS = {'parcel': (42, 16), 'pair': (42, 11), 'stairs': (42, 9), 'rows': (42, 17), 'shelves': (42, 12), 'cluster': (42, 13), 'square': (42, 13), 'circuit': (42, 14), 'tower': (42, 43), 'fullsquare': (42, 20), 'corridor': (42, 60), 'race': (42, 44), 'detour': (42, 49), 'spiral': (42, 71), 'loop': (42, 54), 'clock': (42, 19), 'crazy': (42, 220)}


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
