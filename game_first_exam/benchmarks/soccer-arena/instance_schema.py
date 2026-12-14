BENCHMARK = "soccer-arena"
SCHEMA_VERSION = "1.0.0"
PROGRAM = "soccer-arena-program/1.0"
FIELDS = {"program_protocol", "development_s", "practice_seeds", "official_seeds", "official_repeats_per_side", "practice_opponent_sha256", "half_seconds"}
METRICS = {"xgd"}
REDUCERS = {("family_macro", "1.0.0")}
PROFILES = {"soccer-brain-kit-v1"}


def validate(instance):
    if (type(instance["official_repeats_per_side"]) is not int
            or instance["official_repeats_per_side"] != 2
            or instance["family"] not in {"vs-baseline", "agent-duel"}
            or instance["env_id"] != "soccer-arena-" + instance["family"] + "-v2"
            or instance["program_protocol"] != ("soccer-arena-live/1.0" if instance["family"] == "vs-baseline" else PROGRAM)
            or instance["development_s"] != (900 if instance["family"] == "vs-baseline" else 1800)
            or instance["practice_seeds"] != ([] if instance["family"] == "vs-baseline" else [1, 2, 3]) or instance["half_seconds"] != 300
            or instance["official_seeds"] != list(range(7003, 7010)) or instance["seed"] != 7003
            or instance["max_steps"] is not None):
        raise ValueError("unsupported Soccer Arena rules")
