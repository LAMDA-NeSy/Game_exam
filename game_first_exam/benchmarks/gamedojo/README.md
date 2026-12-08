# GameDojo

Web-game boss fights from [THUSI-Lab/GameDojo](https://github.com/THUSI-Lab/GameDojo) (arXiv 2611.30771) behind the Game Exam adapter contract.

- **Engine**: `bossbench` (gymnasium + Playwright web games), RGB 854x480, engine clock 60 Hz.
- **Action**: compact discrete actions, text form `head=label; head=label`; missing heads default to option 0 (the no-op). The full head/option table is exposed in `spec()["compact_actions"]`.
- **Timing**: `paused` is action-stepped. `virtual_rt` and `wallclock_rt` are the engine's native real-time modes and hold no-op packets while the agent thinks; they are separate from Game Exam's `realtime` scheduler.
- **Scoring**: `win` (boss defeated) is the primary binary; `boss_damage` (fraction of boss HP removed), `outcome`, `seconds` and `player_hp` are retained context.

## Notes and deviations

- The engine bundle (`environments/games/web/**`) is downloaded from the Hugging Face dataset `THUSI-Lab/GameDojo` at a pinned revision; it is not committed here. Playwright Chromium and Node.js are runtime requirements.
- 3D cases (Minecraft) need an OpenGL context and are not part of the first freeze.
- `success` is the native `win` outcome only; a time-out that still damaged the boss counts as a loss, not a success.
