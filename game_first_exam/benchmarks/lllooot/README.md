# LLLOOOT!

The simulator runs [James McNeill and Damien Moore’s game](https://mcneja.itch.io/lllooot) from the [7DRL TypeScript project](https://github.com/mcneja/7drl-2023/tree/85ae99f18ddf667d873a9f72547c5d26f4405d68). The upstream project is titled *Lurk, Leap, Loot*. Its [MIT license](UPSTREAM-LICENSE) accompanies this adapter.

## Five independent heists

| Exam | Native level | Objective | Reference decisions | Limit |
|---|---:|---|---:|---:|
| purse | 1 | Collect one coin | 10 | 55 |
| survey | 2 | Collect two coins and map at least 70% | 22 | 90 |
| escape | 3 | Complete the mansion and leave | 60 | 150 |
| shadow | 4 | Leave with the level ghost bonus | 75 | 155 |
| vault | 5 | Leave with the level ghost bonus and the vault key | 127 | 200 |

The first stage introduces gated movement and coins on furniture. The second adds a patrol. The last three require all loot, complete exploration and an outward move from the edge. The fourth introduces a guard carrying a purse. The fifth adds a key carrier and a larger building with two wings. In the final two exams, entering a chase ends the exam immediately. Alerts and knockouts are compatible with the game's level ghost bonus, awarded for zero spottings in `scoreCompletedLevel`. All reference runs finish at full health with zero spottings.

## Engine and information boundary

`runtime_files.py` retrieves the pinned TypeScript sources and verifies their combined SHA-256. It also verifies the package archives for seedrandom 3.0.5 and TypeScript 4.9.5. `compile.cjs` emits CommonJS modules. The build and the adapter check the resulting runtime digest. The original generator uses seedrandom with the string `42` passed to `initState`. Each exam starts fresh at the native player spawn with five health and zero loot. Levels after the first use `setupLevel` on the same ten-level plan.

The build exports initialization and controller update functions, redirects seedrandom to a local file and disables image imports and animation easing. `engine.cjs` supplies inert canvas, storage, audio and gamepad interfaces. It sends arrow keys, Shift with an arrow, or the period key through the upstream keyboard controller. Movement, sight, lighting, patrols, interaction, noise, inventory and win transitions execute in the original game. Key repeat, camera navigation, menus, idle effects and audio are outside this turn-based interface. The simulator does not load the original artwork or sound files.

The public map uses top-left coordinates. The adapter retains discovered tiles, hides unidentified dark creaky boards and withholds the loot total until full coverage. Guard observations follow the upstream rendering check for visible tiles, speakers and silhouettes within six tiles. They contain facing, overhead state and equipment. Patrol routes, future moves, hidden item positions and RNG state stay private. `spectator.py` draws a new schematic replay from the same observation, one frame per decision plus the initial view.

Blocked inputs cost a decision even if the game clock stays still. Leaving the map also consumes a decision without adding a native turn. The verifier checks the sealed counters against fixed map dimensions, loot supply, explored tile counts, native turn count, guard events, health, exit position and the objective. It does not reconstruct a trajectory from the counters.

## Local build

Use Node.js 18 or later and the Python packages in `requirements.txt`. From this directory run the following commands.

```sh
python runtime_files.py "$HOME/.cache/lllooot"
export LLLOOOT_PATH="$HOME/.cache/lllooot"
```

For an offline build, pass a second directory containing `game.tgz`, `seedrandom.tgz` and `typescript.tgz` from the URLs in `runtime_files.py`. The online path requests only the selected source files, with the pinned source archive as a fallback. Only the verified runtime stays in the simulator image under `/opt/lllooot`. Play after installation is offline.

## Standard evaluation

Each of the [five exams](../../tasks/lllooot/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes one fifth of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/lllooot/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all five wins, a losing control and recordings without a model call.
