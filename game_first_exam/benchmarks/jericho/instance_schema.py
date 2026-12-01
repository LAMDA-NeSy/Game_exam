"""Frozen Jericho configuration; no native imports needed for preflight or grading."""
import re

from config_schema import HASH, validate_engine_versions

SCHEMA_VERSION = "1.0.0"
BENCHMARK = "jericho"
FIELDS = {"engine_versions", "rom", "rom_sha256", "initial_score", "max_score"}
METRICS = {"normalized_score"}
PROFILES = {"parser-feedback-v1"}
REDUCERS = {("family_macro", "1.0.0")}


def validate(value):
    validate_engine_versions(value["engine_versions"], {"jericho": "4.0.0", "numpy": "1.26.4"})
    if not isinstance(value["rom"], str) or not re.fullmatch(r"[a-z0-9-]+\.z[34568]", value["rom"]):
        raise ValueError("invalid Z-machine ROM filename")
    if not isinstance(value["rom_sha256"], str) or not HASH.fullmatch(value["rom_sha256"]):
        raise ValueError("invalid ROM digest")
    if type(value["max_score"]) is not int or value["max_score"] < 1:
        raise ValueError("maximum score must be a positive integer")
    if type(value["initial_score"]) is not int or value["initial_score"] > value["max_score"]:
        raise ValueError("invalid initial score")
    if value["metric_spec"]["success_label"] != "game_won":
        raise ValueError("expected native game_won success label")
