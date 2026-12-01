"""Deterministic legal-action driver for integration, not a trained policy."""
import random

rng = random.Random(0)


def act(view):
    return rng.randrange(len(view["actions"]))
