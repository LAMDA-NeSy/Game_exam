# Roni and Kira

[Original js13kGames release](https://play.js13kgames.com/roni-and-kira/). The image fetches the published page at build time and verifies its SHA-256. No game files are included in this repository. For local tests install Node and the Python requirements, set RONIKIRA_PATH to an empty directory and run `python runtime_files.py "$RONIKIRA_PATH"`.

The bridge invokes the original board constructor, slide and completion functions in a fresh Node context. It replaces DOM animation and sound with synchronous collection counts. Each decision settles a whole slide. Observations expose visible board objects. Replays use schematic tiles. Progression across boards, no retries after death and shared action budgets are exam rules. Reference routes were found by breadth-first search over native moves.

## Standard evaluation

Each of the [five exams](../../tasks/ronikira/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes one fifth of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/ronikira/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all five wins, a losing control and recordings without a model call.
