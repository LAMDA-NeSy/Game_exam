# Neverball

Five official levels run on the [Neverball C server at 3d65ca448b721514dfaaf33f55e8d31231c6c862](https://github.com/Neverball/neverball/tree/3d65ca448b721514dfaaf33f55e8d31231c6c862). Each exam starts a fresh, uncompleted level with its usual locked goal. The [task index](../../tasks/neverball/README.md) links the live recordings and decision limits.

| Level | Original map | Required value | Clock | Main challenge |
|---|---|---:|---:|---|
| Goals | data/map-easy/goals.map | 10 | 45 s | Reach any of twelve goals after collecting a small quota in a walled arena |
| Easy | data/map-easy/easy.map | 10 | 90 s | Collect ten single coins across several groups |
| Hole | data/map-easy/hole.map | 20 | 45 s | Pass a central pit and collect high-value coins near its rim |
| Greed | data/map-easy/greed.map | 24 | 90 s | Brake and turn between successively narrower bridges |
| Ring | data/map-hard/ring.map | 30 | 90 s | Maintain control around a narrow circular path without rails |

## Engine and controls

The simulator builds the original `mapclib` and compiles each unedited map into SOL geometry. A separate native process runs `game_server_init` and `game_server_step(DT)`. Each command sets both joystick axes via `game_set_z` and `game_set_x` for up to 15 updates at 90 Hz. Manual camera 3 stays at the original orientation. The nine values per axis sample the native range from -1 to 1 in quarter steps. The server handles input smoothing, gravity, ball dynamics, collisions, pickups, goal detection, time-out and fall-out. The driver follows the single-level unlock rule in `ball/progress.c` after each update, calling `game_set_goal` once the quota is reached.

Only the native GAME_GOAL outcome scores 1. GAME_TIME and GAME_FALL end the run at 0. Native event order is preserved, including goal detection on a final clock tick. The single-precision clock reaches 45 seconds on tick 4050 and 90 seconds on tick 8101. Decision limits round those tick counts up to whole commands. Player thinking pauses the simulation. There is one attempt, without campaign progression, retries, camera rotation or prior save data. This fixed control sequence uses no random sampling.

The public structured observation supplies the static collision prisms and goals in `spec().course` plus dynamic ball telemetry and remaining coins on each response. The projection rounds horizontal prism coordinates to five decimals. All five maps have stationary vertical-sided solids and fixed coins and goals. Task metadata declares static scenes because the server rotates the gravity vector under player control, with no independently moving obstacles. Momentum and rebounds persist between decisions. The audit video draws that geometry from above with a short motion trail at six frames per second, including the opening position. Neither the OpenGL client nor its audio runs in the simulator. The private fingerprint binds the source bundle and per-step server snapshot. Verification checks sealed metrics against the original clock, coin totals, fall plane, ring locations and terminal status. Floating-point trajectories can vary slightly across architectures.

## Source and licensing

`source.tar.gz` contains only unmodified upstream source files, material definitions, five map files and the original LICENSE.md, under their original paths. Extract it with `tar -xzf source.tar.gz` in an empty directory to review the upstream files. `dimensions.json` records the original texture dimensions needed for UV generation. No bitmap data, compiled program or generated SOL file is stored in the bundle. The headless driver supplies plain file I/O and discards audiovisual notifications. `build.py` reads upstream camera and joystick defaults from config.c and isolates geometry constants from OpenGL declarations in a temporary build directory. Compile locally from this directory with Python 3.12 and a C compiler using `python build.py /tmp/neverball-build` and set `NEVERBALL_BIN=/tmp/neverball-build/neverball` for local tests. Docker builds use /opt/neverball.

The upstream code and levels retain their copyright notices and [Neverball licensing terms](https://github.com/Neverball/neverball/blob/3d65ca448b721514dfaaf33f55e8d31231c6c862/LICENSE.md). Neverball is GPL-2.0-or-later and share/ease.c is GPL-3.0. The headless C driver and combined native executable use GPL-3.0. The corresponding source and [GPL v2](GPL-2.0.txt) and [GPL v3](GPL-3.0.txt) texts are included here.

## Standard evaluation

Version 2.0.0 sets the agent deadlines to 600 / 600 / 90 / 80 / 70 seconds in exam order. The simulator retains the same puzzles, initial states, action caps and win conditions. Wall-clock deadlines include planning, model latency and tool calls. Allow for machine and network differences when comparing results.

Each of the [five exams](../../tasks/neverball/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes one fifth of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/neverball/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all five wins, a losing control and recordings without a model call.
