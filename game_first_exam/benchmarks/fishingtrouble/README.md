# Fishing Trouble

These exams use [Fishing Trouble by Jefvel](https://jefvel.itch.io/fishing-trouble), a single-player fishing game made for Ludum Dare 48. Each run starts in Normal mode with an empty purse and basic equipment. Early exams cover casting and landing fish. Later exams combine timing, depth control, species selection, budgeting and purchases over several days.

## Engine and attribution

The simulator downloads the author's [public HTML5 build](https://html-classic.itch.zone/html/3712461/game.js) at image build time. The release includes the gameplay code and CastleDB tables. The [project page](https://jefvel.itch.io/fishing-trouble) credits Jefvel and lists the code under the [MIT license](https://opensource.org/license/mit) and assets under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [Haxe source repository](https://github.com/jefvel/ld48) includes development changes outside this release. The benchmark pins the browser build itself and distributes no upstream script, artwork or audio files in this repository. All spectator graphics are original diagrams drawn from telemetry.

`runtime_files.py` verifies the SHA-256 digest both at download and at simulator startup. A cold build needs access to the release. A missing or changed dependency is a setup error. For standalone testing, install Node.js 18 or later and the Python dependencies in `requirements.txt`, then run these commands from the benchmark directory.

```sh
export FISHINGTROUBLE_PATH="$HOME/.cache/fishingtrouble"
python runtime_files.py "$FISHINGTROUBLE_PATH"
```

## Headless execution

`driver.mjs` replaces the browser startup call in memory. It loads the embedded data tables, substitutes inert resource loaders for graphics and audio, and attaches the actual PlayState to a 640 by 360 scene. Starting with a fresh play state skips the menu. The scene retains native entity registration and keyboard events. The driver calls the original state update followed by the entity update at 60 Hz. This preserves native acceleration, drag, depth limits, fish spawning, catches, boost timing, arrow queues, sale prices and shop transactions. A deterministic random stream replaces Math.random before starting the day. The recording is a side view with a moving camera, the current gauge or arrow queue, and a live objective panel.

Every action presses and releases the selected keys. Inputs span 12 ticks in the casting phase, 24 while diving and 6 while matching arrows or shopping, using the phase immediately after keydown. Diagonal input outside a dive uses its vertical component only. Automatic reeling and the transition to the shop run until the next decision point. The hook can drift beyond its nominal camera and line limits. Positions and simulated timers are rounded to three decimals, with peak hook depth recorded in whole pixels. Nearby fish and mines are visible over a band extending 340 pixels above the hook and 540 below. A running input hash distinguishes equal-looking trajectories.

## Scoring

Each objective replaces the full game's 30-day debt challenge with a shorter expedition. Complete all requirements together in the shop on or before the specified day. Upgrades count as soon as bought. Entering another day after the deadline, failing a final harvest requirement, or missing an arrow sequence on either of the last two exams ends the run. Purchases within the last shop remain available while the harvest goals are satisfied.

| Exam | Last day | Objective | Reference decisions | Limit |
|---|---:|---|---:|---:|
| landing | 1 | Land one fish | 22 | 65 |
| tackle | 2 | Land 7 fish and buy a line and pole | 89 | 130 |
| shoal | 3 | Land 20 including 5 Basic2, earn 150 and buy a pole and sinker | 185 | 235 |
| deepwater | 4 | Reach 2000 depth, own level 2 line, land 26 including 11 Basic2, earn 275 and miss none | 301 | 355 |
| eel | 5 | Land 35 including an Eel, earn 420, own level 2 line and sinker and miss none | 413 | 470 |

Boost collisions pay partial gold immediately. Only successful arrow sequences add to landed fish. The isolated verifier reconciles the sealed daily sales and any unsold catch with the species totals. It applies each day's hook multiplier and per-fish rounding, adds immediate gold and checks the balance against cumulative equipment costs. It also checks the longest streak, elapsed ticks, date, phase, termination, reward and exam thresholds. The daily sales ledger stays outside the agent observation.

## Standard evaluation

Each of the [five exams](../../tasks/fishingtrouble/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes one fifth of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/fishingtrouble/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all five wins, a losing control and recordings without a model call.
