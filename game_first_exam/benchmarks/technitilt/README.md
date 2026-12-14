# Technicolor Tilt

[Game release](https://play.js13kgames.com/technicolor-tilt/). Docker verifies the published page at build time. For local tests install Node and the Python requirements and run `python runtime_files.py "$TECHNITILT_PATH"` with TECHNITILT_PATH set to an empty directory.

Two native table layouts alternate across eight challenges. The bridge directly invokes the release's game constructor and fixed step physics with a quarter second of held input per action. Audio, inputs from the browser and cosmetic effects are omitted. The schematic video tracks balls, flippers and counters and omits static scenery and obstacles. Exam targets combine score, boss health and reserve size. Reference trajectories were found by sampling control sequences.

## Standard evaluation

Each of the [8 exams](../../tasks/technitilt/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes 1/8 of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/technitilt/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all 8 wins, a losing control and recordings without a model call.
