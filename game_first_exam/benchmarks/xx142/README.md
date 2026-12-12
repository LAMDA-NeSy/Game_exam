# xx142-b2.exe

Five independent time-loop puzzles use all eight original levels of [Ben Clark and Salvatore Previti's 2019 game](https://github.com/bencoder/js13k-2019/tree/39bd729b5f18f82bda6c7b1e094e70521c09fbfd). The [task index](../../tasks/xx142/README.md) links each recording and its frozen instruction.

## Native game

[The upstream MIT license](UPSTREAM-LICENSE) covers the bundled game. `native.mjs` combines settings, math, vectors, collision, level, levels, player, ghost and game from the pinned revision's `src/*.js` files. Browser drawing, sound, title and timer callbacks have inert substitutes. Three marked additions expose the game state, ghost histories and native exit contact for inspection. The original Game, Player, Ghost and Level code handles movement, wall slides, switch occupancy, door toggles, exit detection, ghost removal, replay and expiry. Node.js 18 or newer runs locally with no npm packages.

`engine.mjs` starts one native level at a time. It skips title and rewind animations by ticking through those states without player input. The same 20 Hz game clock advances by one playable tick per request, including pauses. A manual Backspace event (`back`) costs one step and records no extra movement. The adapter rewinds on expiry at 260 ticks unless the exit has been reached, in which case the level clears first. Automatic rewinds consume no extra step. At most four ghosts remain. They follow recorded vectors unconditionally, with native switch and exit checks using the engine's collision-adjusted position. A ghost's last recorded displacement and the release of its switches are one tick apart.

The eight reference routes and the losing control were also run against the unchanged upstream JavaScript with its rendering callbacks intercepted. Player and ghost positions, clock, switch counters and door states matched the driver at all 4,388 input steps. The native test suite compares a diagonal wall slide and a ghost replay against direct button input into Game.

## Evaluation changes

The symbolic observation exposes the full active level, including collision lines, switch modes and door links, instead of the scrolling WebGL camera. It does not include future maps, recorded movement vectors or planned actions. The audit fingerprint includes a digest of current and prior movement histories. The schematic replay draws the live map and clocks once at startup and after every decision. The common recorder encodes at 6 fps, so playback is slower than the native 20 Hz clock. The trusted action log retains every tick.

The adapter starts the next specified level immediately after an exit and discards all previous ghosts. Completion of the last level is the only native win. Rewinds do not end the exam. The verifier checks the selected level sequence, contact coordinates against the original exit radius, loop lengths, manual rewind costs, final clock and total step count. It grades sealed evidence without rerunning user code.

| Exam | Native level IDs | Decision limit | Reference steps | Planning challenge |
|---|---|---:|---:|---|
| echo | 0 | 780 | 190 | Hold one momentary switch while moving on |
| fork | 1 | 1820 | 644 | Coordinate separate branches and two doors |
| parity | 4, 2 | 1040 | 413 | Time overlapping effects on shared doors, including single-use switches |
| relay | 3, 5 | 2340 | 1080 | Chain a persistent toggle with momentary controls, then coordinate a junction |
| core | 6, 7 | 2340 | 1281 | Synchronize long detours and pass through two nested barriers |

The order follows the dependencies between switches and simultaneous paths. The compact parity maps need fewer movements than fork but require reasoning about several overlapping door changes. The budget relative to the reference route decreases from 4.11× to 1.83× across the suite. Each exam allows 600 s. The ordering estimates difficulty from the mechanics and reference play. Model runs were outside this validation.

## Standard evaluation

Version 2.0.0 sets the agent deadlines to 600 / 600 / 90 / 85 / 80 seconds in exam order. The simulator retains the same puzzles, initial states, action caps and win conditions. Wall-clock deadlines include planning, model latency and tool calls. Allow for machine and network differences when comparing results.

Each of the [five exams](../../tasks/xx142/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes one fifth of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/xx142/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all five wins, a losing control and recordings without a model call.
