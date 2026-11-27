"""Thin PTCG adapter: one frozen Pokemon TCG game against a fixed native opponent.

The native engine (ptcg-engine, a pure-Python Pokemon TCG simulator) is kept unmodified.
The opponent is fixed at construction so the two-player, turn-based game becomes a
single-agent episode: when it is the opponent's turn the adapter auto-plays it, and the
agent submits one action per own turn.

The agent acts by submitting the index of one entry of the native legal-action list
(`info["raw_available_actions"]`), which the observation exposes with natural-language
descriptions. The native action objects are passed back by reference, so the adapter
never reconstructs them.
"""
import importlib.metadata
import random
import re
import textwrap

import numpy as np
from PIL import Image, ImageDraw

from contracts import Capabilities, Transition
from encoding import state_hash

# One action per agent turn: a single native action index (0-based).
ACTION_PATTERN = r"^\d{1,3}$"


class Adapter:
    def __init__(self, instance, assets=None):
        self.instance = instance
        for name, version in instance["engine_versions"].items():
            if importlib.metadata.version(name) != version:
                raise ValueError(f"engine version mismatch: {name}")

        from ptcg import PokemonTCG
        from ptcg.core.enums import PlayerId
        self.PlayerId = PlayerId

        self.env = PokemonTCG(
            seed=instance["seed"],
            deck1=instance["deck1"],
            deck2=instance["deck2"],
            record_game=False,
        )
        self.obs, reward, self.done, self.info = self.env.reset()
        self.return_ = float(reward)
        self.steps = 0
        self._opponent_rng = random.Random(instance["seed"] + 1)
        self._autoplay_opponent()

    # ------------------------------------------------------------- native loop helpers

    def _is_agent_turn(self):
        return self.info.get("turn") == self.PlayerId.PLAYER1

    def _opponent_action(self):
        actions = self.info["raw_available_actions"]
        if not actions:
            return None
        if self.info.get("is_choosing_card"):
            return actions[0]  # first valid choice (the minimum required cards)
        return self._opponent_rng.choice(list(actions))

    def _autoplay_opponent(self):
        # Auto-play PLAYER2 until it is PLAYER1's turn (or the game ends).
        while not self.done and not self._is_agent_turn():
            action = self._opponent_action()
            if action is None:
                break
            self.obs, reward, self.done, self.info = self.env.step(action)
            self.return_ += float(reward)

    # ------------------------------------------------------------- contract

    def spec(self):
        return {
            "adapter_version": "1.0.0",
            "capabilities": Capabilities(images=False, action_mode="text", native_truncation=False).to_dict(),
            "action_schema": {"type": "string", "max_length": 4, "pattern": ACTION_PATTERN},
            "observation": "native Pokemon TCG state serialized as JSON; see instruction.md",
            "opponent": self.instance["opponent_policy"],
            "deck1": self.instance["deck1"],
            "deck2": self.instance["deck2"],
        }

    def observe(self):
        observation = self.env.observe(self.PlayerId.PLAYER1)
        observation["available_actions"] = self._available_actions()
        return {"step": self.steps, "done": self.done, "observation": observation}

    def _available_actions(self):
        if self.done or not self._is_agent_turn():
            return []
        actions = self.info["raw_available_actions"]
        return [f"{i}: {a.to_nl()}" for i, a in enumerate(actions)]

    def step(self, action):
        if self.done:
            raise ValueError("episode closed")
        if not self._is_agent_turn():
            raise ValueError("not the agent's turn")
        if not re.fullmatch(ACTION_PATTERN, action):
            raise ValueError("action must be a single action index")
        actions = self.info["raw_available_actions"]
        act = actions[int(action)]
        self.obs, reward, self.done, self.info = self.env.step(act)
        self.steps += 1
        self.return_ += float(reward)
        self._autoplay_opponent()
        return Transition(float(reward), self.done, False)

    def success(self):
        return self.info.get("winner") == self.PlayerId.PLAYER1

    def metrics(self):
        win = int(self.success())
        return {
            "win": win,
            "completion_score": 100 * win,
            "native_return": self.return_,
            "native_steps": self.steps,
        }

    def fingerprint(self):
        # Deterministic initial configuration: both decks and the engine seed. The
        # ptcg-engine RNG is seeded from the instance seed, so the initial deal is
        # reproducible; damage/coin-flip randomness is engine-internal and excluded.
        return state_hash({
            "deck1": self.instance["deck1"],
            "deck2": self.instance["deck2"],
            "seed": self.instance["seed"],
        })

    def frame(self):
        """Audit-video transcript of the current state; not an added observation."""
        obs = self.observe()["observation"]
        lines = [f"PTCG | turn {obs.get('turn_number')} | step {self.steps}"]
        if obs.get("termination_reason"):
            lines.append(f"RESULT: {obs['termination_reason']}")
        lines += ["", "== SELF =="]
        lines += self._describe_side(obs.get("self", {}))
        lines += ["", "== OPPONENT =="]
        lines += self._describe_side(obs.get("opponent", {}))
        if obs.get("stadium"):
            lines += ["", "Stadium: " + ", ".join(c.get("name", "?") for c in obs["stadium"])]
        text = re.sub(r"[^\x20-\x7e\n]", "?", "\n".join(lines))
        canvas = Image.new("RGB", (960, 640), (245, 246, 248))
        draw = ImageDraw.Draw(canvas)
        wrapped = []
        for line in text.splitlines():
            wrapped.extend(textwrap.wrap(line, width=130) or [""])
        draw.multiline_text((20, 18), "\n".join(wrapped[:46]), fill=(20, 25, 35), spacing=3)
        return np.asarray(canvas)

    def _describe_side(self, side):
        out = []
        for card in side.get("active", []):
            out.append("active: " + self._describe_card(card))
        for card in side.get("bench", []):
            out.append("bench: " + self._describe_card(card))
        hand = side.get("hand")
        if hand is None:
            out.append(f"hand: {side.get('hand_count', 0)} cards (hidden)")
        else:
            out.append(f"hand: " + ", ".join(self._describe_card(c) for c in hand))
        out.append(f"deck: {side.get('deck_count', 0)} | prizes: {side.get('prize_count', 0)}")
        return out

    @staticmethod
    def _describe_card(card):
        name = card.get("name", "?")
        hp = card.get("hp")
        energy = card.get("energy") or []
        return f"{name}" + (f" [HP {hp}]" if hp is not None else "") + \
            (f" [{','.join(energy)}]" if energy else "")

    def close(self):
        if hasattr(self.env, "close"):
            self.env.close()
