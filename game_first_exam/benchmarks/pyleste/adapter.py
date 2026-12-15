"""Thin Pyleste adapter: PICO-8 Celeste Classic emulator, one frozen room-clear exam.

Upstream: CelesteClassic/Pyleste at the pinned commit (unmodified). The adapter
freezes the room (a native level id or a custom 16x16 map), the spawn point and
a frame budget. The agent sees the room map, the live objects and the character
state as JSON and submits combined PICO-8 button states; one action is one 1/30 s
native frame. Leaving the room through the top edge ends the episode as success;
the character dying (spikes or the pit) ends it as a failure; the frame budget
ends it as a native truncation.

The engine is deterministic: the same setup and inputs give the same state, so
the pinned initial_state_sha256 is a real calibrated digest, not a placeholder.
"""
import importlib.metadata
import os
import sys
from pathlib import Path

from contracts import Capabilities, Transition
from encoding import state_hash

# The 15 combined PICO-8 button states used by the upstream search examples
# (l=1, r=2, u=4, d=8, z=jump=16, x=dash=32).
ACTIONS = {
    'none': 0, 'left': 1, 'right': 2,
    'jump': 16, 'jump_left': 17, 'jump_right': 18,
    'dash': 32, 'dash_left': 33, 'dash_right': 34,
    'dash_up': 36, 'dash_up_left': 37, 'dash_up_right': 38,
    'dash_down': 40, 'dash_down_left': 41, 'dash_down_right': 42,
}


class Adapter:
    def __init__(self, instance, assets=None):
        self.instance = instance
        for name, version in instance['engine_versions'].items():
            if importlib.metadata.version(name) != version:
                raise ValueError('pyleste dependency version mismatch: ' + name)
        directory = os.environ.get('PYLESTE_DIR', '/srv/pyleste')
        if directory not in sys.path:
            sys.path.insert(0, directory)
        from PICO8 import PICO8
        from Carts.Celeste import Celeste
        import CelesteUtils as utils

        commit_file = Path(os.environ.get(
            'PYLESTE_COMMIT_FILE', str(Path(assets or '/srv') / 'pyleste_commit.txt')))
        if not commit_file.is_file() or commit_file.read_text().strip() != instance['engine_commit']:
            raise ValueError('pyleste source commit pin mismatch; start with the pinned simulator source')
        self._utils = utils
        self.p8 = PICO8(Celeste)
        level = instance['level_id']
        if instance['custom_map']:
            utils.replace_room(self.p8, level, instance['custom_map'])
        utils.load_room(self.p8, level)
        utils.skip_player_spawn(self.p8)
        self.frames = 0
        self.max_frames = instance['native_max_steps']
        self.outcome = None

    def spec(self):
        return {'adapter_version': '1.0.0',
                'capabilities': Capabilities(images=False, action_mode='enum', native_truncation=True).to_dict(),
                'action_schema': {'type': 'string', 'enum': list(ACTIONS)},
                'observation': 'Decoded room map (16x16 semantic characters), objects and character state as JSON '
                               '(map-state-v1).'}

    def _tiles(self):
        g = self.p8.game
        return [[int(self.p8.mget(g.room.x * 16 + tx, g.room.y * 16 + ty)) for tx in range(16)]
                for ty in range(16)]

    _MAP_SYMBOLS = {17: '^', 27: 'v', 43: '>', 59: '<', 18: 's', 22: 'b', 23: 'c', 1: 'p',
                    11: '=', 12: '=', 26: '*', 28: 'F', 64: 'f', 8: 'k', 20: 'C'}

    def _map_symbols(self):
        """The agent-visible room map: semantic characters decoded from the native tile ids,
        so the agent never has to know PICO-8 tile numbers or flag bits."""
        g = self.p8.game
        rows = []
        for ty in range(16):
            row = []
            for tx in range(16):
                tile = int(self.p8.mget(g.room.x * 16 + tx, g.room.y * 16 + ty))
                if tile == 0:
                    row.append('.')
                elif self.p8.fget(tile, 0):
                    row.append('~' if self.p8.fget(tile, 4) else '#')
                else:
                    row.append(self._MAP_SYMBOLS.get(tile, '?'))
            rows.append(''.join(row))
        return rows

    def _objects(self):
        out = []
        for o in self.p8.game.objects:
            if o is None or type(o).__name__ == 'player':
                continue
            out.append({'type': type(o).__name__, 'x': int(o.x), 'y': int(o.y)})
        return out

    def _player(self):
        p = self.p8.game.get_player()
        if p is None or type(p).__name__ != 'player':
            return None
        return {'x': int(p.x), 'y': int(p.y), 'rem_x': float(p.rem.x), 'rem_y': float(p.rem.y),
                'spd_x': float(p.spd.x), 'spd_y': float(p.spd.y), 'grace': int(p.grace),
                'djump': int(p.djump), 'dash_time': int(p.dash_time), 'p_jump': bool(p.p_jump),
                'dash_target_x': float(p.dash_target.x), 'dash_target_y': float(p.dash_target.y)}

    def observe(self):
        g = self.p8.game
        return {'level_id': int(g.room.x + g.room.y * 8), 'outcome': self.outcome,
                'map': self._map_symbols(), 'objects': self._objects(), 'player': self._player()}

    def step(self, action):
        if self.outcome is not None or self.frames >= self.max_frames:
            raise ValueError('episode closed')
        self.p8.set_btn_state(ACTIONS[action])
        self.p8.step()
        self.frames += 1
        p = self.p8.game.get_player()
        if p is not None and type(p).__name__ == 'player_spawn':
            self.outcome = 'exited'
        elif p is None:
            self.outcome = 'dead'
        terminated = self.outcome is not None
        truncated = not terminated and self.frames >= self.max_frames
        return Transition(1.0 if self.outcome == 'exited' else 0.0, terminated, truncated)

    def success(self):
        return self.outcome == 'exited'

    def metrics(self):
        success = int(self.success())
        player = self._player()
        return {'success': success, 'completion_score': 100 * success,
                'native_frames': self.frames, 'native_max_frames': self.max_frames,
                'outcome': self.outcome,
                'final_x': None if player is None else player['x'],
                'final_y': None if player is None else player['y']}

    def fingerprint(self):
        g = self.p8.game
        return state_hash({'adapter': 'pyleste', 'level_id': int(g.room.x + g.room.y * 8),
                           'tiles': self._tiles(), 'objects': self._objects(),
                           'player': self._player(), 'outcome': self.outcome,
                           'freeze': int(g.freeze), 'delay_restart': int(g.delay_restart),
                           'max_djump': int(g.max_djump), 'frames': self.frames})

    def frame(self):
        return None

    def close(self):
        pass
