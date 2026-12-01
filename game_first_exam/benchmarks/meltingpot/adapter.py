"""Trusted native Clean Up construction for live play and independent replay."""
import random
from contextlib import contextmanager

from match_profile import ACTIONS, ROLES, seats


@contextmanager
def open_native(settings, spectator=None):
    from absl import logging
    from meltingpot.python import scenario
    from meltingpot.python.configs.substrates import clean_up

    logging.set_verbosity(logging.ERROR)
    name = settings["scenario"]
    bots = settings["background_pool"]
    is_focal = tuple(settings["is_focal"])
    config = scenario.get_config(name)
    if (config.substrate != "clean_up" or config.roles != ROLES or config.is_focal != is_focal or
            sorted(config.bots_by_role["default"]) != sorted(bots) or
            tuple(getattr(clean_up, action) for action in ACTIONS) != clean_up.ACTION_SET):
        raise ValueError("upstream configuration differs from the frozen scenario")
    random.seed(settings["seed"])
    with scenario.build(name) as env:
        if tuple(spec.num_values for spec in env.action_spec()) != (len(ACTIONS),) * len(seats(settings)):
            raise ValueError("unexpected native focal action spec")
        selected = []
        env.observables().background.names.subscribe(selected.extend)
        if spectator is not None:
            env.observables().substrate.timestep.subscribe(spectator.capture)
        initial = env.reset()
        if not initial.first() or len(selected) != is_focal.count(False) or any(bot not in bots for bot in selected):
            raise ValueError("bad native reset or bot population")
        yield env, initial, selected


def focal_views(timestep, seat_count):
    if len(timestep.observation) != seat_count or len(timestep.reward) != seat_count:
        raise ValueError("unexpected focal count")
    for obs in timestep.observation:
        image = obs["RGB"]
        if set(obs) != {"RGB", "READY_TO_SHOOT"} or image.shape != (88, 88, 3) or str(image.dtype) != "uint8":
            raise ValueError("unexpected native focal observation")
        yield image, float(obs["READY_TO_SHOOT"])


def native_end_reason(discount):
    return "native_terminated" if discount == 0 else "native_truncated"
