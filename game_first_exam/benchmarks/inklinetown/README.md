# Inkline Town

Start as mayor of a small, rich island. Extend the ring road, give settlers a place to live and connect workshops to local resources. Later exams ask you to coordinate production with deliveries to homes, improve street appeal and answer the crown.

## Original game and attribution

[Inkline Town](https://github.com/SandroMaglione/inkline-town) is by Sandro Maglione. See the [browser game](https://inkline.typeonce.games) and [player guide](https://github.com/SandroMaglione/inkline-town/blob/e67c0e6205695ebaac134d59b8210ec660754e34/docs/how-to-play.md).

> Inkline Town
> Copyright 2026 Sandro Maglione (https://typeonce.games)
>
> This product includes software developed by Sandro Maglione
> (https://typeonce.games).

The game is an external [Apache 2.0 dependency](https://github.com/SandroMaglione/inkline-town/blob/e67c0e6205695ebaac134d59b8210ec660754e34/LICENSE). The installer retains the full upstream [NOTICE](https://github.com/SandroMaglione/inkline-town/blob/e67c0e6205695ebaac134d59b8210ec660754e34/NOTICE) and LICENSE alongside the original simulation. The Typeonce name and logo belong to their owner and are outside that licence grant. This repository distributes the exam integration and its independent map diagram. The game code, page, artwork, audio and browser renderer are excluded from the submission.

## Runtime

At build time `runtime_files.py` verifies the GitHub codeload archive at [e67c0e6](https://github.com/SandroMaglione/inkline-town/tree/e67c0e6205695ebaac134d59b8210ec660754e34) with SHA-256. It extracts the unmodified `src/game` modules and package metadata. It checks the npm archives for Ritmo 0.29.0, Ritmo Math 0.29.0 and Effect 4.0.3 using SHA-512 from the upstream lockfile and retains their JavaScript, package manifests and licence files. No npm lifecycle scripts run. The adapter checks a digest of the installed tree before launching Node. Cold builds need network access to GitHub, npm and the container registries. Installation or integrity failures are environment errors.

Node 24 runs the author's TypeScript headless entry point directly. The game creates a new small, rich, 45-minute charter. For each decision the bridge submits at most one native edit, then advances the shipped 60 Hz simulation by ten seconds. A lost term stops on the game's one-second judgment boundary. There is no save loading, restart, bot, rule patch or background clock. A syntactically valid edit that the game declines still consumes its turn. Invalid command syntax is rejected before the clock moves.

## State and score

The read-only view projects the island, building status and staff, household needs, town panel, notices and open crown request. A state fingerprint also commits to the charter and action history. The agent receives structured observations. The recording draws an independent overhead survey of the same map with the latest mayoral command and goals. Buildings and trees use diagram symbols. The centre H marks the hall. Each frame represents a decision boundary, including the initial state.

| Exam | Focus | Reference decisions | Budget |
|---|---|---:|---:|
| settlers | Feed ten homes and reach 36 residents | 4 | 12 |
| smokehouse | Fish locally and smoke the catch | 9 | 18 |
| industry | Supply food, timber, planks and stone at once | 15 | 24 |
| provisions | Serve bread while maintaining food and textile production | 21 | 32 |
| village | Earn village rank, fulfil a crown order and retain citizens | 30 | 44 |

Check all requirements simultaneously, including a nonnegative treasury and a town still in play. Production objectives use the original goods panel's rolling minute and require at least one complete minute. Buying goods leaves local production unchanged. The isolated verifier checks the game clock, residential tiers and capacity, household needs against the census, production report, rank, crown deliveries and terminal flags. The adapter accepts any route that meets the thresholds.

## Standalone setup

Docker installs the dependency automatically. To run locally with Node 24 and Python 3.12, start in this directory and keep the environment variable set for the test process.

```sh
python -m pip install -r requirements.txt
export INKLINETOWN_PATH="$HOME/.cache/inklinetown-e67c0e6"
python runtime_files.py "$INKLINETOWN_PATH"
```

## Standard evaluation

Version 2.0.0 sets the agent deadlines to 240 / 220 / 110 / 105 / 100 seconds in exam order. The simulator retains the same challenges, initial states, action caps and win conditions. Wall-clock deadlines include planning, model latency and tool calls. Allow for machine and network differences when comparing results.

Each of the [five exams](../../tasks/inklinetown/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes one fifth of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/inklinetown/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all five wins, a losing control and recordings without a model call.
