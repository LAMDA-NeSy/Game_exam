# Golden Hour Skatepark

These five exams add objectives to the free-skate mode of [Golden Hour Skatepark by StarKnightt](https://github.com/StarKnightt/skate-park). You can [play the browser release](https://starknightt.github.io/skate-park/) with the Pro controls. Each exam starts at the park's regular spawn, stationary, facing north. A bail ends the attempt. There is no autopilot, respawn, automatic grind or landing assistance.

## External game dependency

The [author's licence statement](https://github.com/StarKnightt/skate-park/blob/5215314c86de30a16f5a6d027f8f84c171852293/README.md#licence-and-credits) says the game code and artwork have no open-source licence. This repository contains the independent benchmark driver, observations, grading rules and recording diagram. The game remains an external dependency under its original terms.

At simulator build time, `runtime_files.py` fetches the [pinned revision](https://github.com/StarKnightt/skate-park/tree/5215314c86de30a16f5a6d027f8f84c171852293) and three npm archives matching its lockfile. It verifies SHA-256 before reading any member. TypeScript 5.9.3 compiles nine native modules to ES modules. The installer resolves relative imports for Node and installs the required parts of Three.js 0.186.1 and three-mesh-bvh 0.9.16. The adapter checks the resulting file tree before starting Node. No npm lifecycle scripts run. The simulator excludes models, textures, sound, browser rendering and the auto-ride module. A cold build needs GitHub codeload and the npm registry. Network failures or changed upstream archives are setup errors.

## Execution and observations

The driver uses the game's park builder, collision geometry, grind lines, input sampler, skateboard physics and trick tracker. Each decision holds a set of scripted keyboard keys for 18 steps at 120 Hz. Input is sampled and the native event queue and score are processed every tick. The first bail ends the current action early. The game-provided random generator is seeded with 42 for construction and seeded again for riding, so the balance perturbations are reproducible. Thinking time does not move the board.

The observation contains rider telemetry rounded to three decimals, the held input, recent event names, active and previous awards, native scores and the objective. Ground speed and finish speed use the reported velocity magnitude. The state fingerprint also covers the action history. The spectator frame shows a magnified board marker and a short trace over an isometric grid. The labelled course features are schematic, and the skyline is decorative. The diagram is recorded once per decision and at the initial position. The agent receives structured observations.

## Objectives and scoring

A line banks when the native clock passes 1.15 seconds of idle riding. Air, grinds, manuals and kickturns can extend a line. Each scored award adds its base points and increases the multiplier by one. A bail clears the active line. Only the latest banked line can qualify. The rider must also be in ride mode at the required speed. The isolated verifier checks the native award lists, hold durations, multipliers, final status and tick counts. Timing thresholds are in whole ticks. Multiple routes and extra tricks are allowed.

| Exam | Focus | Minimum points | Reference points | Decisions used / allowed |
|---|---|---:|---:|---:|
| kickoff | Bank a Kickflip at speed | 250 | 250 | 24 / 55 |
| medley | Connect two flips and a Manual | 2,400 | 2,526 | 34 / 70 |
| rotation | Land both 180 directions, four flip types and a Manual | 8,000 | 8,310 | 46 / 80 |
| transfer | Link the flat rail and long ledge with trick and balance requirements | 8,000 | 10,794 | 86 / 120 |
| coastline | Extend the line across a third feature at the northwest curb | 25,000 | 26,847 | 108 / 145 |

## Host setup

Docker prepares the dependency automatically. For standalone runs, install the Python packages in `requirements.txt` and use Node.js 18 or later. From this directory, install into a dedicated external cache and keep the environment variable set when running tests.

```sh
export SKATEPARK_PATH="$HOME/.cache/golden-hour-skatepark"
python runtime_files.py "$SKATEPARK_PATH"
```

## Standard evaluation

Version 2.0.0 sets the agent deadlines to 240 / 220 / 180 / 80 / 70 seconds in exam order. The simulator retains the same challenges, initial states, action caps and win conditions. Wall-clock deadlines include planning, model latency and tool calls. Allow for machine and network differences when comparing results.

Each of the [five exams](../../tasks/skatepark/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes one fifth of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/skatepark/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all five wins, a losing control and recordings without a model call.
