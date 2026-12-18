"""Shared practice and official execution path."""

import json
import os
import select
import subprocess
import sys
import time

from adapter import ROOT, ZERO, action


class PolicyError(Exception):
    pass


def validate(bundle):
    if not isinstance(bundle, dict) or set(bundle) - {
        "manifest.json",
        "driver.js",
        "params.json",
        "actions.json",
    }:
        raise ValueError("files")
    if (
        not isinstance(bundle.get("manifest.json"), dict)
        or type(bundle["manifest.json"].get("version")) is not int
    ):
        raise ValueError("manifest")
    mode = bundle["manifest.json"].get("mode")
    if mode not in ("actions", "driver") or bundle["manifest.json"] != {
        "mode": mode,
        "version": 1,
    }:
        raise ValueError("manifest")
    if not isinstance(bundle.get("params.json", {}), dict):
        raise ValueError("params")  # noqa: TRY004 - all malformed bundles use ValueError
    if mode == "actions" or "actions.json" in bundle:
        actions = bundle.get("actions.json")
        if not isinstance(actions, list) or not 1 <= len(actions) <= 18000:
            raise ValueError("sequence length")
        for a in actions:
            action(a)
    if mode == "driver" or "driver.js" in bundle:
        source = bundle.get("driver.js")
        if not isinstance(source, str) or not 1 <= len(source.encode()) <= 262144:
            raise ValueError("driver")
    return mode


class Driver:
    def __init__(self, bundle):
        options = (
            {"user": 65534, "group": 65534, "extra_groups": []}
            if os.getuid() == 0
            else {}
        )
        self.p = subprocess.Popen(
            [sys.executable, "-I", str(ROOT / "sandbox.py")],
            cwd="/tmp",
            env={},
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            **options,
        )
        try:
            if self.exchange(json.dumps(bundle).encode() + b"\n") != b"ready\n":
                raise PolicyError
        except BaseException:
            self.close()
            raise

    def exchange(self, data):
        try:
            self.p.stdin.write(data)
            self.p.stdin.flush()
            if select.select([self.p.stdout], [], [], 3)[0]:
                line = self.p.stdout.readline(1024)
                if line.endswith(b"\n"):
                    return line
        except OSError:
            pass
        raise PolicyError

    def next(self, game):
        data = str(game.ticks).encode() + b"\n"
        if game.ticks % 10 == 0:
            data += game.image().tobytes()
        try:
            return action(json.loads(self.exchange(data)))
        except (ValueError, TypeError, RecursionError) as exc:
            raise PolicyError from exc

    def close(self):
        self.p.kill()
        self.p.wait()
        self.p.stdin.close()
        self.p.stdout.close()


def run(game, bundle, sink=None, stop=lambda: False):
    mode = validate(bundle)
    driver = None
    start = time.monotonic()
    try:
        if mode == "driver":
            driver = Driver(bundle)
        else:
            sequence = bundle["actions.json"]
        while game.status == "running" and not stop():
            if time.monotonic() - start > 120:
                raise TimeoutError("simulation watchdog")
            if driver:
                game.advance([driver.next(game)], sink)
            else:
                batch = sequence[game.ticks : game.ticks + 250]
                game.advance(batch or [ZERO] * 250, sink)
    except PolicyError:
        game.status = "policy_error"
    finally:
        if driver:
            driver.close()
