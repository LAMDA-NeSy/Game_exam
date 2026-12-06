from tag_schema import FIELDS, METRICS, PROFILES, REDUCERS, SCHEMA_VERSION, validate_profile

BENCHMARK = "colt-express"


def validate(instance):
    validate_profile(instance, "ColtExpress", {
        "duel": (2, 0, 96, 250),
        "heist": (4, 1, 768, 250),
        "crowded-train": (6, 2, 512, 250),
    })
