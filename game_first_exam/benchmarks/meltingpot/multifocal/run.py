"""Build and run one isolated Melting Pot Clean Up match and native verifier."""
import argparse
from contextlib import suppress
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import uuid

from match_profile import MATCH_TIMEOUT, SCENARIOS, profile, seats
from seat_harbor import EVALUATION_OPTIONS, SeatJobs, freeze_seat_profiles, seat_profiles
from submission import read_controller

HERE = Path(__file__).resolve().parent
ISOLATION = [
    "--network=none", "--read-only", "--cap-drop=ALL", "--security-opt=no-new-privileges",
    "--tmpfs", "/tmp:rw,nosuid,nodev,size=32m",
    "--log-driver=local", "--log-opt=max-size=1m", "--log-opt=max-file=2",
]
NATIVE_LIMITS = ["--cpus=1", "--memory=3g", "--pids-limit=192", f"--user={os.getuid()}:{os.getgid()}"]
CONTROLLER_LIMITS = ["--cpus=0.5", "--memory=128m", "--pids-limit=32"]


def docker(*args, timeout=45, **kwargs):
    return subprocess.run(["docker", *map(str, args)], timeout=timeout, check=True, **kwargs)


def bind(path, target, mode="ro"):
    return ["--volume", f"{path}:{target}:{mode}"]


def outside_checkout(output):
    if output.is_relative_to(HERE.parents[3]):
        raise ValueError("match output must be outside the checkout")


def run(output, controller, disconnect_seat, *, authoring=None, spectator=False,
        scenario="clean_up_0", seed=3, online=None, credentials=None, hosts=(), decision_seconds=None):
    outside_checkout(output)
    mode = "online" if online is not None else "frozen"
    settings = profile(scenario, seed, mode, decision_seconds)
    seat_numbers = seats(settings)
    if online is not None:
        online = freeze_seat_profiles(online, credentials or {})
        source = json.dumps(online, sort_keys=True, separators=(",", ":")).encode()
        binding_key = "seat_profiles_sha256"
    else:
        source = read_controller(controller)
        binding_key = "controller_sha256"
    digest = hashlib.sha256(source).hexdigest()
    native_args = (digest, scenario, seed, mode, decision_seconds or "")
    if authoring is not None and digest != authoring["controller_sha256"]:
        raise ValueError("controller changed since Harbor verification")
    output.mkdir(mode=0o700, parents=True)
    if online is None:
        frozen = output / "controller.py"
        frozen.write_bytes(source)
        frozen.chmod(0o444)
    else:
        jobs = SeatJobs(output, online, credentials or {}, hosts)
    evidence = output / "sim"
    evidence.mkdir()
    with tempfile.TemporaryDirectory(prefix=".focal-", dir=output) as scratch:
        scratch = Path(scratch)
        images = {}
        for target in (("sim", "controller") if online is None else ("sim",)):
            iid = scratch / f"{target}.iid"
            with (output / f"build-{target}.log").open("wb") as log:
                docker("build", "--platform=linux/amd64", "--target", target, "--iidfile", iid,
                       "-f", HERE / "Dockerfile", HERE.parent, stdout=log, stderr=subprocess.STDOUT, timeout=1200)
            images[target] = iid.read_text().strip()
        provenance = {
            "profile": settings, binding_key: digest, "images": images,
            "disconnect_control_seat": disconnect_seat,
        }
        if authoring is not None:
            provenance["harbor_authoring"] = authoring
        if online is not None:
            provenance["seats"] = {
                seat: {
                    "agent": config["name"],
                    "model": config.get("model_name"),
                    "evaluation_options": {key: config["kwargs"][key] for key in EVALUATION_OPTIONS
                                           if key in config.get("kwargs", {})},
                }
                for seat, config in online.items()
            }
        (output / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")

        for seat in seat_numbers:
            (scratch / str(seat)).mkdir(mode=0o755)
        nonce = uuid.uuid4().hex[:12]
        names = {}

        def start(label, limits, mounts, image, *args):
            name = names[label] = f"meltingpot-{nonce}-{label}"
            docker("run", "--detach", "--name", name, *ISOLATION, *limits, *mounts, image, *args,
                   stdout=subprocess.DEVNULL)
            return name

        try:
            # /peers is a private tmpfs in sim; only each slot's own directory is shared.
            mounts = ["--tmpfs", "/peers:rw,nosuid,nodev,size=1m"]
            for seat in seat_numbers:
                mounts += bind(scratch / str(seat), f"/peers/{seat}", "rw")
            if spectator:
                live = output / "live"
                live.mkdir(mode=0o700)
                mounts += bind(live, "/spectator", "rw")
            sim = start("sim", NATIVE_LIMITS, mounts + bind(evidence, "/evidence", "rw"),
                        images["sim"], "play", *native_args)
            if online is None:
                for seat in seat_numbers:
                    start(f"seat-{seat}", CONTROLLER_LIMITS,
                          bind(frozen, "/submission/controller.py") + bind(scratch / str(seat), "/peer"),
                          images["controller"], *(["3"] if seat == disconnect_seat else []))
                status = docker("wait", sim, capture_output=True, text=True, timeout=MATCH_TIMEOUT).stdout.strip()
            else:
                for seat in seat_numbers:
                    jobs.start(seat, scratch / str(seat))
                with subprocess.Popen(["docker", "wait", sim], stdout=subprocess.PIPE, text=True) as waiting:
                    try:
                        status = jobs.wait_for_sim(waiting, evidence, MATCH_TIMEOUT + settings["connect_timeout_s"] + 60)
                    finally:
                        if waiting.poll() is None:
                            waiting.terminate()
            if status != "0":
                raise RuntimeError(f"sim failed with exit code {status}; see {output / 'sim.log'}")
        finally:
            for label, name in names.items():
                with suppress(subprocess.SubprocessError, OSError), (output / f"{label}.log").open("wb") as log:
                    docker("logs", name, stdout=log, stderr=subprocess.STDOUT)
            if names:
                with suppress(subprocess.SubprocessError, OSError):
                    docker("rm", "--force", *names.values(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if online is not None:
                provenance["harbor_trials"] = jobs.finish()
                (output / "provenance.json").write_text(json.dumps(provenance, indent=2) + "\n")

        verifier = f"meltingpot-{nonce}-verifier"
        try:
            with (output / "verifier.log").open("wb") as log:
                result = docker("run", "--rm", "--name", verifier, *ISOLATION, *NATIVE_LIMITS, *bind(evidence, "/evidence"),
                                images["sim"], "verify", *native_args, stdout=subprocess.PIPE, stderr=log, timeout=MATCH_TIMEOUT)
        except (subprocess.SubprocessError, KeyboardInterrupt):
            with suppress(subprocess.SubprocessError, OSError):
                docker("rm", "--force", verifier, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            raise
        verified = json.loads(result.stdout)
        if verified.get(binding_key) != digest:
            raise ValueError("match verifier returned a different input digest")
        if online is not None:
            verified["seats"] = provenance["seats"]
            verified["harbor_trials"] = provenance["harbor_trials"]
        (output / "result.json").write_text(json.dumps(verified, indent=2, allow_nan=False) + "\n")
        return verified


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?", help="new output directory outside the repository")
    parser.add_argument("--scenario", choices=SCENARIOS, default="clean_up_0")
    parser.add_argument("--seed", type=int, default=3)
    parser.add_argument("--list", action="store_true", help="list the frozen scenario IDs and seat counts")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--controller", type=Path, help="single Python file with act(view) -> int")
    source.add_argument("--author-profile", type=Path, help="native Harbor agent profile for controller authoring")
    source.add_argument("--seat-profile", action="append", metavar="SEAT=JSON",
                        help="native Harbor agent profile for one online seat, repeat for every seat")
    parser.add_argument("--seat-env", action="append", default=[], metavar="SEAT:TARGET=HOST_VAR",
                        help="map an environment variable into a specific Harbor job")
    parser.add_argument("--allow-agent-host", action="append", default=[], metavar="HOST")
    parser.add_argument("--decision-seconds", type=int, help="online timeout per tick (default 120)")
    parser.add_argument("--disconnect-seat", type=int,
                        help="negative control: stop the selected seat before its fourth action")
    parser.add_argument("--spectator", action="store_true", help="publish live match snapshots under live/")
    args = parser.parse_args()
    if args.list:
        for scenario, (count, _) in SCENARIOS.items():
            print(f"{scenario}\t{count} focal / {7 - count} background")
        return 0
    if args.output is None:
        parser.error("provide an output directory")
    try:
        settings = profile(args.scenario, args.seed)
        if args.disconnect_seat is not None and (args.seat_profile or args.disconnect_seat not in seats(settings)):
            raise ValueError("disconnect control requires a valid frozen seat")
        if not args.seat_profile and (args.seat_env or args.allow_agent_host or args.decision_seconds is not None):
            raise ValueError("seat environment and host options require online profiles")
        mapping, credentials = {}, {}
        for item in args.seat_profile or []:
            seat_str, path = item.split("=", 1)
            seat = int(seat_str)
            if seat in mapping:
                raise ValueError(f"duplicate profile for seat {seat}")
            mapping[seat] = Path(path)
        for item in args.seat_env:
            pair, host_var = item.split("=", 1)
            seat_str, target = pair.split(":", 1)
            seat = int(seat_str)
            if seat not in mapping or not target.isidentifier() or not os.environ.get(host_var):
                raise ValueError(f"invalid or unavailable environment mapping for seat {seat}")
            credentials.setdefault(seat, {})[target] = host_var
        online = seat_profiles(mapping, len(seats(settings))) if args.seat_profile else None
        if online is not None:
            profile(args.scenario, args.seed, "online", args.decision_seconds)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    output = args.output.resolve()
    options = {"spectator": args.spectator, "scenario": args.scenario, "seed": args.seed}
    if args.author_profile:
        from author import author

        outside_checkout(output)
        controller, provenance = author(output, args.author_profile)
        result = run(output / "match", controller, args.disconnect_seat, authoring=provenance, **options)
    else:
        result = run(output, args.controller or HERE / "reference.py", args.disconnect_seat,
                     online=online, credentials=credentials, hosts=args.allow_agent_host,
                     decision_seconds=args.decision_seconds, **options)
    print(json.dumps({key: result[key] for key in ("reason", "steps", "controller_failure",
                                                  "focal_returns", "focal_per_capita_return")}, indent=2))
    return int(result["focal_per_capita_return"] is None)


if __name__ == "__main__":
    raise SystemExit(main())
