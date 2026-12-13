# Hot Property

[Hot Property by Edu Lazaro](https://github.com/edulazaro/hot-property) is a firefighting game set in Ordino, Andorra. In the [browser release](https://edulazaro.itch.io/hot-property), a suspended bucket supplies the helicopter. Wind carries both water and embers, and smoke damages the aircraft. Each of these five missions starts with the original burning window and a full 200-litre bucket.

## External game dependency

The [MIT licence](https://github.com/edulazaro/hot-property/blob/19857b3c8086eae47267ecdb8b1665fd1e27fdc4/LICENSE.md) covers the game code. The [author excludes the music](https://github.com/edulazaro/hot-property/blob/19857b3c8086eae47267ecdb8b1665fd1e27fdc4/README.md#license). This repository contains the benchmark driver, tests, grading rules and independent incident diagram. The simulator omits the music, assets, browser shell and original renderer.

At build time `runtime_files.py` verifies SHA-256 for the [fixed revision](https://github.com/edulazaro/hot-property/tree/19857b3c8086eae47267ecdb8b1665fd1e27fdc4) and TypeScript 5.9.3 archives before reading any members. It transpiles the constants, layout, state, logic, texts and types modules to ES2022 and adds explicit extensions for Node module resolution. The installation retains the compiled modules and MIT notice. The adapter verifies the build digest at startup. Cold builds need GitHub codeload and the npm registry. Archive and dependency errors are setup failures.

Docker prepares the engine automatically. For standalone tests use Node.js 18 or later and the Python packages in `requirements.txt`. Install from this directory into an empty external cache and leave the variable set for tests.

```sh
export HOTPROPERTY_PATH="$HOME/.cache/hotproperty"
python runtime_files.py "$HOTPROPERTY_PATH"
```

## Controls and evidence

The driver creates a new native state and calls `resetGame` with the default fire. One decision feeds up to 30 keyboard control records into the original 60 Hz `update` loop. Directional keys can be held for 5, 15 or 30 ticks per axis. All native calls to Math.random, including particle and sound choices, share a deterministic linear congruential sequence starting at seed 42. Identical inputs reproduce the same wind, fires and vehicle arrivals. The engine stops at the start of the native loss sequence so the last input can be shorter.

The agent sees rounded flight and bucket data, current wind, active windows, wet or burnt windows, property totals and vehicle positions. The observation omits future wind targets, random state, ignition clocks and the supply stop before parking. Window values contribute to the native score on extinguishing or burning out. Every successful suppression counts, including the ground crew's work and repeat visits. A temporarily clear skyline can soon receive another ember.

The verifier checks the clock, incident counts and values, aircraft and property losses, delivery window and water balance. Each award entry gives the decision, fires extinguished, value saved, windows burnt and value lost during that decision. Property values use thousands of euros. The starting supply plus actual river intake plus the net increase from a truck swap, minus water poured, must equal water remaining.

The recording uses a separate diagram built from public observations. Blue windows indicate wet flats. Crosses mark losses. Flames and smoke are schematic. The plotted water samples show every fifth live drop. The values on the right compare progress with the mission thresholds at the current decision.

## Progression

| Mission | Reference outcome | Decisions used / allowed |
|---|---|---:|
| alarm | First fire out with 122 L remaining | 6 / 18 |
| river | 2 fires out, 117 L collected, full bucket back above the river | 16 / 36 |
| containment | 7 fires out, €22.84 million saved, no active fires or losses | 48 / 64 |
| resupply | 13 fires out, 507 L collected, 240 L bucket acquired | 82 / 112 |
| nightwatch | Level 3, 19 fires out, €67.63 million saved, 636 L collected, no losses | 131 / 158 |

## Standard evaluation

Version 2.0.0 sets the agent deadlines to 240 / 220 / 90 / 85 / 80 seconds in exam order. The simulator retains the same challenges, initial states, action caps and win conditions. Wall-clock deadlines include planning, model latency and tool calls. Allow for machine and network differences when comparing results.

Each of the [five exams](../../tasks/hotproperty/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes one fifth of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/hotproperty/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all five wins, a losing control and recordings without a model call.
