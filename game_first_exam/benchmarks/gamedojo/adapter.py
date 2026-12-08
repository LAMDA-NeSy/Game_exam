"""GameDojo web-game boss fight behind the Game Exam adapter contract."""
import bossbench
from bossbench.compact import make_compact_env
from contracts import Capabilities, Transition
from encoding import png, state_hash


class Adapter:
    def __init__(self, instance, assets=None):
        self.instance = instance
        self.env = make_compact_env(
            instance["case_id"],
            time_mode=instance["time_mode"],
            difficulty=instance["difficulty"],
        )
        self.obs, self.info = self.env.reset(seed=instance["seed"])

    def spec(self):
        return {
            "adapter_version": "1.0.0",
            "capabilities": Capabilities(images=True, action_mode="text", native_truncation=True).to_dict(),
            "action_schema": {"type": "string", "pattern": r"^[a-z]+=[a-z0-9_]+(\s*;\s*[a-z]+=[a-z0-9_]+)*$", "max_length": 256},
            "observation": "Native 854x480 RGB image returned by reset/step, PNG transport only.",
            "compact_actions": self.env.compact_spec.table(),
        }

    def observe(self):
        return {"image_png_base64": png(self.obs)}

    def step(self, action):
        self.obs, reward, terminated, truncated, self.info = self.env.step(action)
        return Transition(float(reward), bool(terminated), bool(truncated))

    def success(self):
        return self.info.get("outcome") == "win"

    def metrics(self):
        v = self.env.unwrapped.verifier()
        return {"win": int(v["win"]), "boss_damage": v["boss_damage"],
                "outcome": v["outcome"], "seconds": v["seconds"],
                "player_hp": v["player_hp"]}

    def fingerprint(self):
        return state_hash(self.env.unwrapped.snap["state"])

    def frame(self):
        return self.obs

    def close(self):
        self.env.close()
