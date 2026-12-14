# SHUTTLEDECK

[Original release](https://play.js13kgames.com/shuttledeck/). Cold builds fetch and verify the published game. For local tests install Node and the Python requirements and run `python runtime_files.py "$SHUTTLEDECK_PATH"` with SHUTTLEDECK_PATH set to an empty directory.

The bridge runs native card taps, shuffling, flight updates and collisions at 60 Hz with a seeded random stream. It replaces the final transition animation with its destination scene and exposes a read-only snapshot. Each action covers 30 frames or ends at the scene change. Recordings use a schematic spectator. The fourteen flights are independent, with a fresh lane deck instead of campaign purchases. Starting shield is three for flights 1–8 and increases by one per flight thereafter. Mineral and shield quotas are exam objectives. Reference routes were selected by sampling policies against the native simulation.

## Standard evaluation

Each of the [14 exams](../../tasks/shuttledeck/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes 1/14 of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/shuttledeck/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all 14 wins, a losing control and recordings without a model call.
