# Tank Maze Duel

[Original game by wesmcd6](https://github.com/wesmcd6/tank/tree/2d2156173b762705f0e1d094ec37a0b430ddc944) under the MIT license. Set TANKMAZE_PATH to an empty directory and run `python runtime_files.py "$TANKMAZE_PATH"` to fetch the pinned release for local use. Node is required.

The simulator runs the original game loop, score rules, four maps and three CPU modes. It replaces the random map draw with the named map and uses a fixed random stream for each match. Each command spans up to sixty fixed updates at 60 Hz. Turning lasts twelve updates. Scoring stops a command and advances the intermission before the next observation. Audio, canvas drawing, menu navigation and local two-player mode are omitted. The replay shows a schematic overhead view. Reference inputs were found by seeded search. Scoring targets span a single point through a complete match, with a tighter opponent score limit in later tasks.

## Standard evaluation

Each of the [12 exams](../../tasks/tankmaze/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes 1/12 of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/tankmaze/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all 12 wins, a losing control and recordings without a model call.
