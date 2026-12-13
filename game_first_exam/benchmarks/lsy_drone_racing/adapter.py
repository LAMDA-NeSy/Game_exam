"""Trusted native environment. Never import a submission here."""
import hashlib
import json
import os
from pathlib import Path
import sys
import tomllib

# Limit JAX pools even when Docker exposes all CPUs on the school server.
if hasattr(os, "sched_getaffinity"):
    os.sched_setaffinity(0, sorted(os.sched_getaffinity(0))[:4])

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "native"))

import crazyflow  # establishes SCIPY_ARRAY_API before JAX imports SciPy
import gymnasium
import numpy as np
from gymnasium.wrappers.jax_to_numpy import JaxToNumpy
from ml_collections import ConfigDict
import lsy_drone_racing.envs  # registers the single-player environment
from contracts import Transition

CAPS = dict(images=False, action_mode="text", timing="action-stepped", native_truncation=True)


def config(level):
    return tomllib.loads((ROOT / f"level{level}.toml").read_text())


def public_config():
    env = config(0)["env"]
    return {"env": {key: env[key] for key in ("track", "freq", "sensor_range", "control_mode")}}


def command(values):
    if (not isinstance(values, list) or len(values) != 16
            or any(type(x) not in (float, int) for x in values)):
        raise ValueError("expected 16 numbers")
    try:
        a = np.asarray(values, dtype=np.float32)
    except OverflowError as exc:
        raise ValueError("command out of range") from exc
    if not np.isfinite(a).all():
        raise ValueError("command out of range")
    return a


class Adapter:
    def __init__(self, instance, assets=None):
        cfg = config(instance["level"])
        cfg["sim"]["render"] = False
        e = cfg["env"]
        if assets is not None:
            if instance["level"] != 0:
                raise ValueError("only practice supports edits")
            e["track"] = assets["track"]
            e["randomizations"] = assets["randomizations"]
        self.env = JaxToNumpy(gymnasium.make(
            e["id"], freq=e["freq"], sim_config=ConfigDict(cfg["sim"]),
            sensor_range=e["sensor_range"], control_mode=e["control_mode"],
            track=ConfigDict(e["track"]), disturbances=ConfigDict(e["disturbances"]),
            randomizations=ConfigDict(e.get("randomizations", {})), seed=instance["seed"]))
        self.reset(instance["seed"])

    def reset(self, seed):
        self.obs, _ = self.env.reset(seed=seed)
        self.steps = 0
        self.done = False
        self.total = 0.
        self.history = hashlib.sha256(str(seed).encode())

    def spec(self):
        return dict(capabilities=CAPS.copy(), adapter_version="1.0.0",
                    action_schema=dict(type="string", pattern=r"^\[.*\]$", max_length=4096))

    def observe(self):
        return {k: np.asarray(v).tolist() for k, v in self.obs.items()}

    def step(self, action):
        if self.done:
            raise ValueError("race ended")
        if not isinstance(action, str) or len(action) > 4096:
            raise ValueError("action must be a JSON array")
        a = command(json.loads(action))
        self.obs, r, t, tr, _ = self.env.step(a)
        self.steps += 1
        self.done = t or tr
        self.total += r
        self.history.update(a.tobytes())
        return Transition(r, t, tr)

    def success(self):
        return int(self.obs["n_gates_passed"]) == len(self.obs["gate_sequence"])

    def metrics(self):
        return dict(gates=int(self.obs["n_gates_passed"]), steps=self.steps, native_return=self.total)

    def fingerprint(self):
        h = self.history.copy()
        h.update(json.dumps([self.observe(), self.metrics(), self.done], sort_keys=True).encode())
        return h.hexdigest()

    def frame(self):
        return None

    def close(self):
        self.env.close()
