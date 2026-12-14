# Robot Coder

[Published game](https://play.js13kgames.com/robot-coder/). A cold build downloads and checks the published page. To run locally install Node and the Python requirements and run `python runtime_files.py "$ROBOTCODER_PATH"` with ROBOTCODER_PATH set to an empty directory.

The bridge evaluates the original board, robot and level definitions without the DOM editor. It uses the native instruction interpreter and target check. Audio is disabled. Tasks select maps directly and restrict the editor to appending primitive and loop instructions and one final run. Each queued instruction costs one action. No edits or restarts are available. Recordings show the queue and final board, without intermediate animation during execution. Reference programs were found by searching native transitions and compressing repeated substrings. Programs are checked for balanced loops and limited to 1024 interpreter steps.

## Standard evaluation

Version 4.0.0 sets the agent deadlines to 180 / 150 / 100 / 48 / 32 / 30 / 28 / 27 / 26 / 25 / 24 / 23 / 22 / 21 seconds in exam order. The simulator retains the same challenges, initial states, action caps and win conditions. Wall-clock deadlines include planning, model latency and tool calls. Allow for machine and network differences when comparing results.

Each of the [14 exams](../../tasks/robotcoder/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes 1/14 of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/robotcoder/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all 14 wins, a losing control and recordings without a model call.
