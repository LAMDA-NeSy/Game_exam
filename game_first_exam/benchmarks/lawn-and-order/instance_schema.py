from tag_schema import FIELDS, METRICS, PROFILES, REDUCERS, SCHEMA_VERSION, validate_profile

BENCHMARK = "lawn-and-order"


def validate(instance):
    validate_profile(instance, "LawnAndOrder", {
        "duel": (2, 0, 128, 160),
        "neighborhood": (4, 1, 384, 160),
        "full-committee": (6, 2, 768, 160),
    })
