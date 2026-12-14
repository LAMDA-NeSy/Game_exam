BENCHMARK = "llm_racing"
SCHEMA_VERSION = "1.0.0"
PROGRAM = "llm-racing-program/1.0"
FIELDS = {"program_protocol", "development_s", "practice_seed", "practice_tracks", "official_tracks"}
METRICS = {"valid_track_count"}
REDUCERS = {("family_macro", "1.0.0")}
PROFILES = {"driver-kit-v1"}
PRACTICE = ["monaco", "silverstone", "portimao"]
EVENTS = {"smoke": (["silverstone"], ["silverstone", "proto-ring"]),
          "championship": (PRACTICE, PRACTICE + ["barcelona", "spa", "proto-ring"])}


def validate(instance):
    expected = EVENTS.get(instance["family"])
    if (expected != (instance["practice_tracks"], instance["official_tracks"])
            or instance["program_protocol"] != PROGRAM or instance["development_s"] != 1800
            or type(instance["practice_seed"]) is not int or instance["practice_seed"] != 1
            or instance["seed"] != 2026 or instance["max_steps"] is not None
            or instance["env_id"] != "llm-racing-" + instance["family"] + "-v1"):
        raise ValueError("unsupported racing rules")
