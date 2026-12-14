"""Run native Soccer Arena live matches, with one Harbor trial per leg."""
import contextlib
import json
import os
import subprocess
import tempfile
import time
import tomllib
import uuid
from pathlib import Path

from account_failure_check import check
from submission import sha
from metric_rules import validate_leg

def run_live_leg(node, harbor, profile, directory, config, engine, seed, side, repeat,
                 starter, opponent, image, referee_env, compose_overlay, verify_replay):
    prefix = "soccer-live-" + uuid.uuid4().hex
    out = directory / f"leg-{seed}-{side}-{repeat}"
    kickoff = directory / (out.name + ".kickoff")
    agent_end = directory / (out.name + ".agent-end")
    hashes = [sha(starter.read_bytes()), sha(opponent.read_bytes())]
    if side == "away":
        hashes.reverse()
    name = prefix
    # Keep the host path short for AF_UNIX. On split daemons place this root in a shared mount.
    sockets = Path(os.environ.get("SOCCER_SOCKET_ROOT", "/tmp")).resolve()
    with tempfile.TemporaryDirectory(prefix="sa-", dir=sockets) as private:
        socket_dir = Path(private) / "s"
        socket_dir.mkdir(mode=0o755)
        mount = str(socket_dir)
        overlay = directory / (out.name + ".compose.json")
        overlay.write_text(json.dumps({"services": {"main": {"volumes": [{
            "type": "bind", "source": mount, "target": "/run/soccer-live", "read_only": True,
        }]}}}))
        referee = [node, str(engine / "play.js"), "--brain", str(starter), "--opponent", str(opponent),
                   "--side", side, "--seed", str(seed), "--repeat", str(repeat), "--mode", "live",
                   "--worker-image", image, "--worker-prefix", prefix, "--out", str(out),
                   "--live-socket-dir", mount, "--kickoff-file", str(kickoff), "--agent-end-file", str(agent_end)]
        agent = [harbor, "run", "-c", str(config), "-c", str(profile), "--jobs-dir", str(directory / "jobs"),
                 "--job-name", name, "--plugin", "soccer_live_start:SoccerLiveStart",
                 "--extra-docker-compose", str(overlay), "-y"]
        profile_data = json.loads(profile.read_text())["agents"][0].get("kwargs", {}).get("config", {})
        if profile_data.get("model_provider") == "deepseek":
            agent += ["--allow-agent-host", "api.deepseek.com"]
        if compose_overlay:
            agent += ["--extra-docker-compose", str(compose_overlay)]
        env = os.environ.copy()
        env["PYTHONPATH"] = os.pathsep.join(x for x in (str(Path(__file__).parent), env.get("PYTHONPATH")) if x)
        env["SOCCER_KICKOFF_FILE"] = str(kickoff)
        env["SOCCER_AGENT_END_FILE"] = str(agent_end)
        with out.with_suffix(".log").open("x") as log:
            process = subprocess.Popen(referee, stdout=log, stderr=subprocess.STDOUT, env=referee_env)
            try:
                if len(os.fsencode(socket_dir / "arena.sock")) > 107:
                    raise ValueError("set SOCCER_SOCKET_ROOT to a shorter Docker-visible path")
                for _ in range(600):
                    if (socket_dir / "arena.sock").is_socket():
                        break
                    if process.poll() is not None:
                        raise RuntimeError("live referee exited before binding")
                    time.sleep(0.1)
                else:
                    raise RuntimeError("live referee socket was unavailable")
                subprocess.run(agent, env=env, check=True, timeout=2700)
                if not kickoff.is_file():
                    raise RuntimeError("Harbor did not start the live match")
                process.wait(timeout=900)
                if process.returncode:
                    raise RuntimeError("live referee failed")
                results = list((directory / "jobs" / name).glob("*/result.json"))
                if len(results) != 1:
                    raise RuntimeError("expected one completed native Harbor trial")
                result = json.loads(results[0].read_text())
                error = (result.get("exception_info") or {}).get("exception_type")
                trial_config = json.loads((results[0].parent / "config.json").read_text())
                task_path = Path(trial_config["task"]["path"])
                task_conf = tomllib.loads((task_path / "task.toml").read_text())
                if task_conf["metadata"]["protocol"] != "soccer-arena-live/1.0":
                    raise RuntimeError("Harbor trial did not run the live task")
                if error not in (None, "AgentTimeoutError") or check(str(results[0].parent)).get("stop"):
                    raise RuntimeError("Harbor model or trial failed")
                replay = json.loads((out / "result.json").read_text())
                validate_leg(replay, seed, side, hashes, repeat=repeat, live=True)
                verify_replay(out / "replay.arena.gz", replay)
            except (OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError) as exc:
                return {"status": "infrastructure_error", "seed": seed, "side": side, "repeat": repeat,
                        "job": name, "error": str(exc)}
            finally:
                if process.poll() is None:
                    process.terminate()
                    with contextlib.suppress(subprocess.TimeoutExpired):
                        process.wait(timeout=5)
                    if process.poll() is None:
                        process.kill()
                        process.wait()
                with contextlib.suppress(OSError, subprocess.SubprocessError):
                    subprocess.run(["docker", "rm", "-f", prefix + "-0", prefix + "-1", prefix + "-validate"],
                                   env=referee_env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)
    seat = int(side == "away")
    return {"status": replay["reason"], "seed": seed, "side": side, "repeat": repeat, "job": name,
            "result": str(out / "result.json"), "score_home_away": replay["score"], "a_xgd": replay["xgd"],
            "goals_a": replay["score"][seat], "goals_b": replay["score"][1-seat],
            "versions_a": replay["versions"][seat]}
