"""Check the native Harbor oracle and zero-action controls without a model."""
import json
import sys
from pathlib import Path


def read(path):
    return json.loads(path.read_text())


def check(job, agent, steps, deliveries, reason):
    (result_path,) = job.glob("*/result.json")
    trial = result_path.parent
    result = read(result_path)
    final = read(trial / "artifacts/data/final.json")
    rewards = read(trial / "verifier/reward.json")
    if (result.get("exception_info") or result["agent_info"]["name"] != agent
            or result["task_name"].split("/")[-1] != "minimetro-delta-i05-standard"
            or final["reason"] != reason or final["steps"] != steps
            or final["metrics"]["deliveries"] != deliveries or not rewards["result_valid"]
            or rewards["primary_score"] != deliveries or rewards["success"] != int(deliveries > 0)
            or read(job / "game-provenance.json")["status"] != "complete"
            or not read(job / "game-report/summary.json")["complete"]
            or read(trial / "artifacts/data/recording.json")["render_error"] is not None):
        raise ValueError(f"unexpected {agent} evidence in {job}")
    print(agent, steps, deliveries, reason)


if __name__ == "__main__":
    check(Path(sys.argv[1]), "oracle", 1148, 22, "native_terminated")
    check(Path(sys.argv[2]), "nop", 0, 0, "agent_finished")
