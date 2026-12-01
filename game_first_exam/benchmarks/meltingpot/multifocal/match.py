"""Trusted per-tick adapter and independent native replay for Clean Up."""
import base64
import hashlib
import io
import json
import logging
import os
import socket
import sys
import time
from contextlib import ExitStack
from pathlib import Path

from adapter import focal_views, native_end_reason, open_native
from match_profile import ACTIONS, NATIVE_MAX_STEPS, ROLES, profile, seats
from online import Online
from wire import ControllerFailure, MAX_VIEW, joint_actions, set_deadline


def encode(data):
    return json.dumps(data, allow_nan=False, separators=(",", ":")).encode()


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def png_base64(image):
    from PIL import Image

    stream = io.BytesIO()
    Image.fromarray(image).save(stream, format="PNG")
    return base64.b64encode(stream.getvalue()).decode("ascii")


class Spectator:
    def __init__(self, directory, settings):
        self.path = directory / "meltingpot-clean-up.json"
        self.scenario = settings["scenario"]
        self.world = None
        self.next_sample = 0
        self.returns = [0.] * len(seats(settings))

    def capture(self, timestep):
        self.world = timestep.observation[0].get("WORLD.RGB")

    def publish(self, timestep, tick, actions, reason=None):
        now = time.monotonic()
        if reason is None and now < self.next_sample:
            return
        self.next_sample = now + 0.5
        names = [ACTIONS[action] for action in actions] if actions is not None else None
        temporary = self.path.with_suffix(".tmp")
        try:
            snapshot = {
                "schema": "meltingpot-live/1.0",
                "env_id": self.scenario,
                "updated_at": time.time(),
                "done": reason is not None,
                "reason": reason,
                "success": timestep.last() if reason is not None else None,
                "final_steps": tick if reason is not None else None,
                "observation": {
                    "step": tick,
                    "action": ", ".join(names) if names is not None else None,
                    "actions": names,
                    "reward": None if timestep.first() else sum(map(float, timestep.reward)) / len(self.returns),
                    "return": sum(self.returns) / len(self.returns),
                    "focal_returns": self.returns,
                    "frame_png_base64": png_base64(self.world) if self.world is not None else None,
                },
            }
            temporary.write_bytes(encode(snapshot) + b"\n")
            temporary.replace(self.path)
        except (OSError, ValueError):
            logging.getLogger(__name__).warning("Could not publish a Clean Up spectator snapshot")


def public_packets(timestep, tick, seat_count):
    packets = []
    for seat, (image, ready) in enumerate(focal_views(timestep, seat_count)):
        packet = encode({
            "tick": tick,
            "role": ROLES[seat],
            "actions": ACTIONS,
            "image_png_base64": png_base64(image),
            "READY_TO_SHOOT": ready,
            "reward": None if timestep.first() else float(timestep.reward[seat]),
            "discount": float(timestep.discount),
        })
        if len(packet) > MAX_VIEW:
            raise ValueError("oversize native observation")
        packets.append(packet)
    return packets


def evidence_row(timestep, tick, actions, seat_count):
    return {
        "tick": tick,
        "actions": actions,
        "observations": [[sha256(image.tobytes()), ready] for image, ready in focal_views(timestep, seat_count)],
        "rewards": None if timestep.first() else [float(reward) for reward in timestep.reward],
        "discount": float(timestep.discount),
        "step_type": timestep.step_type.name,
    }


def listen(stack, base, settings):
    listeners = []
    for seat in seats(settings):
        path = base / str(seat) / "seat.sock"
        peer = stack.enter_context(socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET))
        peer.bind(str(path))
        path.chmod(0o666)
        peer.listen(1)
        listeners.append(peer)
    return listeners


def connect(stack, listeners, timeout):
    deadline = time.monotonic() + timeout
    peers = []
    for seat, listener in enumerate(listeners):
        try:
            set_deadline(listener, deadline)
            peers.append(stack.enter_context(listener.accept()[0]))
        except (TimeoutError, socket.timeout) as exc:
            raise ControllerFailure(seat, "connect_timeout") from exc
    return peers


def play(base, output, binding, settings, spectator=None):
    trace = output / "episode.jsonl"
    count = len(seats(settings))
    with ExitStack() as stack:
        online = Online(count, output, settings) if settings["mode"] == "online" else None
        if online:
            online.listen(stack, base)
        else:
            listeners = listen(stack, base, settings)
        env, timestep, bots = stack.enter_context(open_native(settings, spectator))
        tick, failure, last_actions = 0, None, None
        with trace.open("xb") as log:
            log.write(encode(evidence_row(timestep, tick, None, count)) + b"\n")
            if spectator is not None:
                spectator.publish(timestep, tick, last_actions)
            try:
                if online:
                    online.ready(public_packets(timestep, tick, count))
                else:
                    peers = connect(stack, listeners, settings["connect_timeout_s"])
                while not timestep.last():
                    if tick >= NATIVE_MAX_STEPS:
                        raise ValueError("native frame bound exceeded without LAST")
                    if online:
                        actions = online.actions()
                    else:
                        actions = joint_actions(peers, public_packets(timestep, tick, count), tick,
                                                len(ACTIONS), settings["tick_timeout_s"])
                    timestep = env.step(actions)
                    tick += 1
                    log.write(encode(evidence_row(timestep, tick, actions, count)) + b"\n")
                    if online and not timestep.last():
                        online.update(tick, public_packets(timestep, tick, count))
                    if spectator is not None:
                        last_actions = actions
                        for seat, reward in enumerate(timestep.reward):
                            spectator.returns[seat] += float(reward)
                        if not timestep.last():
                            spectator.publish(timestep, tick, last_actions)
            except ControllerFailure as exc:
                failure = {"seat": exc.seat, "reason": exc.reason}
                if exc.pending_seats is not None:
                    failure["pending_seats"] = exc.pending_seats
        reason = "controller_failure" if failure else native_end_reason(float(timestep.discount))
        seal = {
            "profile": settings, **binding, "trace_sha256": sha256(trace.read_bytes()),
            "background_bots": bots, "steps": tick, "controller_failure": failure,
        }
        temporary = output / "seal.json.tmp"
        temporary.write_bytes(encode(seal) + b"\n")
        os.replace(temporary, output / "seal.json")
        if spectator is not None:
            spectator.publish(timestep, tick, last_actions, reason)
        if online:
            online.finish(base, tick, public_packets(timestep, tick, count), reason)


def verify(output, binding, settings):
    """Replay native dynamics in a new process; never load any controller."""
    sealed = json.loads((output / "seal.json").read_bytes())
    trace = (output / "episode.jsonl").read_bytes()
    if (sealed["profile"] != settings or any(sealed[key] != value for key, value in binding.items()) or
            sealed["trace_sha256"] != sha256(trace)):
        raise ValueError("wrong profile, controller or trace digest")
    rows = trace.splitlines()
    if (not 1 <= len(rows) <= NATIVE_MAX_STEPS + 1 or
            type(sealed["steps"]) is not int or sealed["steps"] != len(rows) - 1):
        raise ValueError("bad trace length")
    count = len(seats(settings))
    totals = [0.] * count
    with open_native(settings) as (env, timestep, bots):
        if bots != sealed["background_bots"]:
            raise ValueError("background policy sample differs in replay")
        for tick, encoded in enumerate(rows):
            row = json.loads(encoded)
            actions = row["actions"]
            if tick:
                if (timestep.last() or not isinstance(actions, list) or len(actions) != count or
                        any(type(action) is not int or not 0 <= action < len(ACTIONS) for action in actions)):
                    raise ValueError(f"invalid joint action at tick {tick}")
                timestep = env.step(actions)
                totals = [total + float(reward) for total, reward in zip(totals, timestep.reward)]
            elif actions is not None:
                raise ValueError("initial row must not apply actions")
            if encode(row) != encode(evidence_row(timestep, tick, actions, count)):
                raise ValueError(f"native replay differs at tick {tick}")
        complete = timestep.last()
        discount = float(timestep.discount)
    failure = sealed["controller_failure"]
    if complete:
        if failure is not None:
            raise ValueError("native completion cannot also be a controller failure")
        reason = native_end_reason(discount)
    else:
        if not isinstance(failure, dict) or set(failure) not in ({"seat", "reason"}, {"seat", "reason", "pending_seats"}):
            raise ValueError("missing or invalid controller failure")
        seat, failure_reason = failure["seat"], failure["reason"]
        timeout_reasons = {"connect_timeout", "action_timeout", "match_timeout"}
        if (failure_reason not in timeout_reasons | {"disconnected", "invalid_action",
                                                     "agent_finished", "seat_infrastructure"}
                or (failure_reason == "connect_timeout" and sealed["steps"] != 0)):
            raise ValueError("invalid controller failure reason")
        if "pending_seats" in failure:
            pending = failure["pending_seats"]
            if (failure_reason not in timeout_reasons or not isinstance(pending, list) or not pending
                    or any(type(slot) is not int or slot not in seats(settings) for slot in pending)
                    or pending != sorted(set(pending))):
                raise ValueError("invalid pending seats")
            expected = pending[0] if len(pending) == 1 and failure_reason != "match_timeout" else None
            if (seat is not None and type(seat) is not int) or seat != expected:
                raise ValueError("invalid timeout attribution")
        elif type(seat) is not int or seat not in seats(settings):
            raise ValueError("invalid failing seat")
        reason = "controller_failure"
    return {
        "profile": settings, **binding, "trace_sha256": sealed["trace_sha256"],
        "reason": reason, "controller_failure": failure, "steps": sealed["steps"],
        "native_discount": discount, "focal_returns": totals,
        "focal_per_capita_return": sum(totals) / len(totals) if complete else None,
        "verified_by_native_replay": True,
    }


if __name__ == "__main__":
    command, digest, scenario, seed, mode, decision_seconds = sys.argv[1:]
    settings = profile(scenario, int(seed), mode, int(decision_seconds) if decision_seconds else None)
    binding = {"seat_profiles_sha256" if mode == "online" else "controller_sha256": digest}
    if command == "play":
        directory = Path("/spectator")
        play(Path("/peers"), Path("/evidence"), binding, settings,
             Spectator(directory, settings) if directory.is_dir() else None)
    elif command == "verify":
        print(encode(verify(Path("/evidence"), binding, settings)).decode())
    else:
        raise SystemExit("expected play or verify")
