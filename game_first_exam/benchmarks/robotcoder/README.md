# Robot Coder

[Published game](https://play.js13kgames.com/robot-coder/). A cold build downloads the published page and checks its SHA-256 digest. For local use, install Node.js and the Python requirements. Set `ROBOTCODER_PATH` to an empty cache directory and run `python runtime_files.py "$ROBOTCODER_PATH"` from here.

The benchmark covers every non-tutorial map exactly once, using indices 3 through 23 from the original level list. The bridge loads the native boards, robot, loop interpreter and target check. It replaces the editor with an append-only queue and skips audio. The recordings show the queue and board at decision boundaries. A run executes in one action, so the intermediate moves are not animated.

Every map gets one program. Each primitive, loop opener and loop closer uses one source symbol. Each loop has a fixed repeat count and contributes one opener to its static loop count, regardless of nesting. Both delimiters execute once per iteration. A nested program must satisfy its map's source, interpreter and loop limits simultaneously. An unbalanced program fails before execution. Execution stops at the first error or at the safety ceiling of 1024 ticks, even when the last target is already filled.

The corridor, spiral and loop exams require three, two and two maps respectively. A successful intermediate run opens the next board with an empty queue. Unused program capacity cannot raise the next map's caps. The deadline and decision budget span the whole exam. The verifier checks map order, delivery totals, loop expansion cost, budgets and completed-map count against the sealed episode.

Reference programs combine searches over courier routes, repeated movement patterns and nested-loop compression. The reference routes establish feasibility. The minimum possible program lengths may be shorter.

## Standard evaluation

Version 6.0.0 sets the agent deadlines to 150 / 144 / 106 / 68 / 55 / 48 / 45 / 43 / 41 / 40 / 39 / 38 / 37 / 36 / 35 / 34 / 33 seconds in exam order. The simulator retains the same challenges, initial states, action caps and win conditions. Wall-clock deadlines include planning, model latency and tool calls. Allow for machine and network differences when comparing results.

Each of the [17 exams](../../tasks/robotcoder/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes 1/17 of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/robotcoder/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all 17 wins, a losing control and recordings without a model call.
