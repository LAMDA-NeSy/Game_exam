from tag_schema import FIELDS, METRICS, PROFILES, REDUCERS, SCHEMA_VERSION, validate_profile

BENCHMARK = "sushi-go"


def validate(instance):
    validate_profile(instance, "SushiGo", {
        "duel": (2, 0, 128, 160),
        "draft": (3, 1, 384, 160),
        "full-table": (5, 2, 768, 160),
    })
