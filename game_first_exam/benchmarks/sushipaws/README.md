# Sushi Paws · Conveyor Clash

This suite plays a single round of [Clyde Junior's game](https://github.com/clydejuniorscripts/sushi-paws-conveyor-clash/tree/3b01b4af9c11913206943eb696a863a3c64c87a9) (MIT) against its built-in AI. [Play the browser version](https://clydejuniorscripts.github.io/sushi-paws-conveyor-clash/).

## Running the game

The first Docker build needs internet access. The installer retrieves the pinned source archive and the required Three.js 0.180.0 modules, verifies their SHA-256 checksums and retains the MIT notices. The package and dependency install scripts never run. To prepare a native checkout, use Node.js 18 or later, install the Python requirements, run `python runtime_files.py /path/to/empty/directory` from here, then set `SUSHIPAWS_PATH` to that directory. Sessions verify the complete build on startup and run offline.

`diner.mjs` calls the original game methods for movement, dish selection, AI, bonuses, combos and end-of-round ranking. It replaces wall-clock rendering with a fixed 60 Hz clock and supplies a seeded random stream. The graphical scene manager is disabled, UI, sound, particles and saves are inert, and the countdown is automatic. Cosmetic random draws can differ from a browser session. The overhead recording is a separate drawing of the observation, with native coordinates, servings and standings.

## Interface

Each decision holds a direction for a quarter second. Use `wait` or `d0` through `d15` in clockwise steps of 22.5 degrees from right. Optional suffixes are `+dash` on the first tick, then `+eat` on tick 15. The native timer crosses zero on tick 4501, so the last decision of a full match advances one tick. Each command returns the four cats, the conveyor, scores, active effects, latest completed bite and objective. The exam instructions include the scoring and control details.

`metric_rules.py` checks the simulator's completed bite history, chain lengths, score changes, ranking and game clock. A Golden Plate bonus adds points independently of Golden sushi. The first two objectives resolve immediately upon success. The final three require an official finish, including the tiebreak used by the engine.

## Standard evaluation

Version 3.0.0 sets the agent deadlines to 240 / 220 / 90 / 50 / 45 seconds in exam order. The simulator retains the same challenges, initial states, action caps and win conditions. Wall-clock deadlines include planning, model latency and tool calls. Allow for machine and network differences when comparing results.

Each of the [five exams](../../tasks/sushipaws/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes one fifth of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/sushipaws/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all five wins, a losing control and recordings without a model call.
