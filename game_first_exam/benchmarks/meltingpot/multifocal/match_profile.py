"""Frozen Clean Up scenarios from the v2.0.0 registry."""
SCENARIOS = {
    "clean_up_0": (3, ("cleaner_0", "cleaner_1")),
    "clean_up_1": (4, ("consumer_0", "consumer_1")),
    "clean_up_2": (3, ("puppet_alternator_first_cleans_0",)),
    "clean_up_3": (3, ("puppet_alternator_first_eats_0",)),
    "clean_up_4": (6, ("puppet_low_threshold_reciprocator_0",)),
    "clean_up_5": (5, ("puppet_high_threshold_reciprocator_0",)),
    "clean_up_6": (6, ("puppet_high_threshold_reciprocator_0",)),
    "clean_up_7": (2, ("puppet_high_threshold_reciprocator_0",)),
    "clean_up_8": (6, ("puppet_nice_low_threshold_reciprocator_0",)),
}
ACTIONS = ("NOOP", "FORWARD", "BACKWARD", "STEP_LEFT", "STEP_RIGHT", "TURN_LEFT", "TURN_RIGHT",
           "FIRE_ZAP", "FIRE_CLEAN")
ROLES = ("default",) * 7
NATIVE_MAX_STEPS = 5000
MATCH_TIMEOUT = 600
# Harbor can spend the full build budget before starting its pinned 360 s agent setup.
SEAT_BUILD_TIMEOUT = 1200
SEAT_STARTUP_TIMEOUT = SEAT_BUILD_TIMEOUT + 360 + 240
SEAT_EXECUTION_TIMEOUT = SEAT_STARTUP_TIMEOUT + MATCH_TIMEOUT + 60


def profile(scenario="clean_up_0", seed=3, mode="frozen", decision_seconds=None):
    if scenario not in SCENARIOS or type(seed) is not int or not 0 <= seed < 2**31:
        raise ValueError("invalid Clean Up scenario or seed")
    if mode not in {"frozen", "online"}:
        raise ValueError("invalid Clean Up mode")
    if decision_seconds is not None and (mode != "online" or type(decision_seconds) is not int
                                         or not 1 <= decision_seconds <= MATCH_TIMEOUT):
        raise ValueError("decision seconds must be between 1 and 600 in online mode")
    count, bots = SCENARIOS[scenario]
    return {
        "schema": "meltingpot-clean-up/1",
        "scenario": scenario,
        "seed": seed,
        "mode": mode,
        "roles": list(ROLES),
        "is_focal": [seat < count for seat in range(len(ROLES))],
        "background_pool": [f"clean_up__{bot}" for bot in bots],
        "source_commit": "700f646626c46b34292ae72b7007305afc85e8c0",
        "action_names": list(ACTIONS),
        "native_max_steps": NATIVE_MAX_STEPS,
        "connect_timeout_s": SEAT_STARTUP_TIMEOUT if mode == "online" else 90,
        "tick_timeout_s": (decision_seconds or 120) if mode == "online" else 5,
        "match_timeout_s": MATCH_TIMEOUT,
    }


def seats(settings):
    return range(sum(settings["is_focal"]))
