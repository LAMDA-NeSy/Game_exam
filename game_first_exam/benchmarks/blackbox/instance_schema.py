from config_schema import validate_engine_versions

SCHEMA_VERSION = "1.0.0"
BENCHMARK = "blackbox"
FIELDS = {"engine_commit", "engine_versions", "params"}
METRICS = {"success"}
PROFILES = {"native-board-rgb-v1"}
REDUCERS = {("family_macro", "1.0.0")}
PRESETS = {"compact": "w5h5m3M3", "classic": "w16h16m10M16", "variable": "w20h20m13M22"}


def validate(value):
    validate_engine_versions(value["engine_versions"], {"gymnasium": "1.1.1", "numpy": "2.2.6", "pygame": "2.6.1"})
    if (value["engine_commit"] != "9116c7b19b492993449e0c55b579c71e0c818d23"
            or value["env_id"] != "rlp/BlackBox-v0" or value["family"] not in PRESETS
            or value["params"] != PRESETS[value["family"]]
            or value["metric_spec"]["success_label"] != "native_solved"):
        raise ValueError("invalid frozen Black Box profile")
