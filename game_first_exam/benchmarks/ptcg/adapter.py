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
import os
import random
import re
import textwrap

import numpy as np
from PIL import Image, ImageDraw

from contracts import Capabilities, Transition
from encoding import state_hash

_BENCH_DIR = os.path.dirname(os.path.abspath(__file__))

# One action per agent turn: a single native action index (0-based).
ACTION_PATTERN = r"^\d{1,3}$"

# The engine's preset deck pool; the frozen instance draws its deck from this pool
# (seeded, so the draw is reproducible).
DECKS = ["charizard_ex", "gholdengo_ex", "miraidon_ex", "lugia_archeops", "gardevori_ex"]


class Adapter:
    def __init__(self, instance, assets=None):
        self.instance = instance
        for name, version in instance["engine_versions"].items():
            if importlib.metadata.version(name) != version:
                raise ValueError(f"engine version mismatch: {name}")

        from ptcg import PokemonTCG
        from ptcg.core.enums import PlayerId
        self.PlayerId = PlayerId

        rng = random.Random(instance["seed"])
        self._deck1 = rng.choice(DECKS)
        self._deck2 = rng.choice(DECKS)
        self.env = PokemonTCG(
            seed=instance["seed"],
            deck1=self._deck1,
            deck2=self._deck2,
            record_game=False,
        )
        self.obs, reward, self.done, self.info = self.env.reset()
        self.return_ = float(reward)
        self.steps = 0
        self._opponent_rng = random.Random(instance["seed"] + 1)
        self._autoplay_opponent()
        self._observations = [self.env.observe(self.PlayerId.PLAYER1)]

    # ------------------------------------------------------------- native loop helpers

    def _is_agent_turn(self):
        return self.info.get("turn") == self.PlayerId.PLAYER1

    def _opponent_action(self):
        actions = self.info["raw_available_actions"]
        if not actions:
            return None
        if self.info.get("is_choosing_card"):
            return actions[0]  # first valid choice (the minimum required cards)
        if self.instance.get("opponent_policy") == "first":
            return actions[0]  # the engine's built-in "first-action" policy
        if self.instance.get("opponent_policy") == "greedy":
            return self._greedy_action(actions)
        if self.instance.get("opponent_policy") == "llm":
            return self._llm_action(actions)
        return self._opponent_rng.choice(list(actions))

    def _greedy_action(self, actions):
        # Mirrors poke-env's MaxBasePowerPlayer: attack with the highest-damage
        # move, else the most productive setup (energy > evolve > play pokemon),
        # else the first legal action.
        from ptcg.core.action import (
            AttackAction,
            AttachEnergyAction,
            EvolvePokemonAction,
            PlayPokemonAction,
        )
        attacks = [a for a in actions if isinstance(a, AttackAction)]
        if attacks:
            return max(attacks, key=lambda a: a.attack.damage)
        for cls in (AttachEnergyAction, EvolvePokemonAction, PlayPokemonAction):
            for a in actions:
                if isinstance(a, cls):
                    return a
        return actions[0]

    def _llm_action(self, actions):
        # Build a natural-language prompt from PLAYER2's observation and ask DeepSeek
        # to choose one legal action by its 1-based number. Invalid/blank answers fall
        # back to a random legal action.
        obs = self.env.observe(self.PlayerId.PLAYER2)
        lines = [f"You are playing a Pokemon TCG match. It is turn {obs.get('turn_number')}."]
        side = obs.get("self", {})
        lines.append(
            f"Your side: prize {side.get('prize_count')} · hand {side.get('hand_count')} · "
            f"deck {side.get('deck_count')} · discard {len(side.get('discard') or [])}"
        )
        for card in (side.get("active") or []) + (side.get("bench") or []):
            if isinstance(card, dict):
                hp = card.get("hp")
                hp_s = f" [HP {hp}]" if hp is not None else ""
                energy = ",".join(card.get("energy") or [])
                lines.append(f"  {card.get('name', '?')}{hp_s}" + (f" [E:{energy}]" if energy else ""))
        hand = side.get("hand") or []
        if hand:
            lines.append("Your hand: " + ", ".join(c.get("name", "?") for c in hand if isinstance(c, dict)))
        opp = obs.get("opponent", {})
        lines.append(
            f"Opponent: prize {opp.get('prize_count')} · hand {opp.get('hand_count')} · "
            f"deck {opp.get('deck_count')}"
        )
        for card in (opp.get("active") or []) + (opp.get("bench") or []):
            if isinstance(card, dict):
                hp = card.get("hp")
                hp_s = f" [HP {hp}]" if hp is not None else ""
                lines.append(f"  {card.get('name', '?')}{hp_s}")
        events = obs.get("auto_events") or []
        if events:
            lines.append("Recent events:")
            lines += [f"  {e}" for e in events[-4:]]
        lines.append("Available actions:")
        lines += [f"  {i + 1}. {a.to_nl()}" for i, a in enumerate(actions)]
        lines.append("Respond with only the number of your chosen action, no punctuation.")
        response = self._llm_call("\n".join(lines))
        try:
            index = int(response.strip()) - 1
            return actions[index]
        except (ValueError, IndexError):
            return self._opponent_rng.choice(list(actions))

    def _llm_call(self, prompt):
        import json
        import urllib.request

        key = os.environ.get("OPENAI_API_KEY") or os.environ.get("DEEPSEEK_API_KEY", "")
        url = os.environ.get("LLM_API_URL", "https://api.deepseek.com/chat/completions")
        model = os.environ.get("LLM_MODEL", "deepseek-chat")
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": "You are a strong competitive Pokemon TCG player. Choose the best legal action."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
            "max_tokens": 8,
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
        )
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"].strip()

    def _autoplay_opponent(self):
        # Auto-play PLAYER2 until it is PLAYER1's turn (or the game ends). Each
        # opponent action is a distinct event, so capture the board after it for a
        # per-event replay.
        while not self.done and not self._is_agent_turn():
            action = self._opponent_action()
            if action is None:
                break
            self.obs, reward, self.done, self.info = self.env.step(action)
            self.return_ += float(reward)
            self._observations.append(self.env.observe(self.PlayerId.PLAYER1))

    # ------------------------------------------------------------- contract

    def spec(self):
        return {
            "adapter_version": "1.0.0",
            "capabilities": Capabilities(images=False, action_mode="text", native_truncation=False).to_dict(),
            "action_schema": {"type": "string", "max_length": 4, "pattern": ACTION_PATTERN},
            "observation": "native Pokemon TCG state serialized as JSON; see instruction.md",
            "opponent": self.instance["opponent_policy"],
            "deck1": self._deck1,
            "deck2": self._deck2,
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
        index = int(action)
        if index < 0 or index >= len(actions):
            raise ValueError(f"illegal action index {index} (0..{len(actions) - 1})")
        act = actions[index]
        self.obs, reward, self.done, self.info = self.env.step(act)
        self.steps += 1
        self.return_ += float(reward)
        self._autoplay_opponent()
        self._observations.append(self.env.observe(self.PlayerId.PLAYER1))
        return Transition(float(reward), self.done, False)

    def success(self):
        return self.info.get("winner") == self.PlayerId.PLAYER1

    def metrics(self):
        # Called from finalize(), before Harbor collects artifacts: write the HTML
        # spectator board so it is captured even though close() runs after collection.
        self._write_replay_html()
        win = int(self.success())
        return {
            "win": win,
            "completion_score": 100 * win,
            "native_return": self.return_,
            "native_steps": self.steps,
        }

    def _write_replay_html(self):
        try:
            import replay_renderer
            from pathlib import Path
            Path("/data").mkdir(parents=True, exist_ok=True)
            cache = os.path.join(_BENCH_DIR, "card_images.json")
            Path("/data/replay.html").write_text(
                replay_renderer.render(self._observations, cache), encoding="utf-8"
            )
        except Exception:
            pass

    def fingerprint(self):
        # Deterministic initial configuration: the seeded deck draw and the engine
        # seed. The ptcg-engine RNG is seeded from the instance seed, so the deal is
        # reproducible; damage/coin-flip randomness is engine-internal and excluded.
        return state_hash({
            "deck1": self._deck1,
            "deck2": self._deck2,
            "seed": self.instance["seed"],
        })

    def frame(self):
        """Audit-video transcript of the current state, mirroring the engine's `ptcg play`
        console layout: header, recent events, both players' board, hand and legal actions."""
        obs = self.observe()["observation"]
        lines = [
            f"PTCG ENGINE  Turn {obs.get('turn_number')} · Decision {obs.get('timestep')} "
            f"· Seed {self.instance['seed']} · Opponent: {self.instance['opponent_policy']}",
            f"Deck: {self._deck1} · Opponent deck: {self._deck2}",
        ]
        if obs.get("termination_reason"):
            lines.append(f"RESULT: {obs['termination_reason']}")
        lines.append("-" * 72)
        for event in (obs.get("auto_events") or [])[-6:]:
            lines.append(f"  {event}")
        lines += self._render_player("OPPONENT", obs.get("opponent", {}))
        if obs.get("stadium"):
            lines.append("STADIUM: " + ", ".join(c.get("name", "?") for c in obs["stadium"]))
        lines += self._render_player("YOU", obs.get("self", {}))
        lines.append("YOUR HAND:")
        lines += self._render_hand(obs.get("self", {}).get("hand") or [])
        lines.append("LEGAL ACTIONS:")
        lines += self._render_actions(obs)
        text = re.sub(r"[^\x20-\x7e\n]", "?", "\n".join(lines))
        canvas = Image.new("RGB", (960, 720), (245, 246, 248))
        draw = ImageDraw.Draw(canvas)
        wrapped = []
        for line in text.splitlines():
            wrapped.extend(textwrap.wrap(line, width=100) or [""])
        draw.multiline_text((20, 18), "\n".join(wrapped[:48]), fill=(20, 25, 35), spacing=3)
        return np.asarray(canvas)

    @staticmethod
    def _render_player(label, side):
        out = [f"{label} · {str(side.get('id', '?')).upper()}"]
        out.append(
            f"  Prize {side.get('prize_count', 0)} · Hand {side.get('hand_count', 0)} · "
            f"Deck {side.get('deck_count', 0)} · Discard {len(side.get('discard') or [])}"
        )
        cards = (side.get("active") or []) + (side.get("bench") or [])
        for i, card in enumerate(cards):
            if not isinstance(card, dict):
                continue
            slot = "Active" if i == 0 else f"Bench {i}"
            name = card.get("name", "?")
            hp = card.get("hp")
            hp_str = f" [HP {hp}]" if hp is not None else ""
            energy = ",".join(card.get("energy") or []) or "-"
            tool = ",".join(card.get("tool") or []) or "-"
            out.append(f"  {slot:<7} {name}{hp_str}  [E:{energy}] [T:{tool}]")
        return out

    @staticmethod
    def _render_hand(hand):
        if not hand:
            return ["  Empty"]
        out = []
        for card in hand[:8]:
            if not isinstance(card, dict):
                continue
            name = card.get("name", "?")
            set_name = card.get("set_name", "?")
            number = card.get("number", "?")
            energy = ",".join(card.get("energy") or []) or "-"
            out.append(f"  {name} ({set_name} {number})  [E:{energy}]")
        return out

    def _render_actions(self, obs):
        actions = obs.get("available_actions") or []
        if not actions:
            return ["  (none)"]
        return [f"  {a}" for a in actions[:10]]

    def close(self):
        if hasattr(self.env, "close"):
            self.env.close()
