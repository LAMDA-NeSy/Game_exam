# Push Back

[Game release](https://play.js13kgames.com/push-back/). The simulator fetches the published page and verifies its SHA-256. For standalone testing use the container environment with QuickJS and Mesa, set FLUIDPUSH_PATH to an empty directory, then run `python runtime_files.py "$FLUIDPUSH_PATH"`.

The bridge loads native levels and runs the original GLSL passes through software GLES with a 256-square viewport. It supplies the WebGL calls used by this release. Native green-pixel classification drives observations. The menu, hints and pointer overlays are omitted. Each action drags relative to the current marker centroid for eight frames.

The first three boards test the distance of the nearest marker and the visible population. The other nine add checkpoints sampled at fixed decisions. At each checkpoint the marker centroid must lie inside the required rectangle, the nearest marker must pass a distance threshold and enough green samples must remain. Every action also has a minimum population requirement. An early checkpoint miss ends the episode immediately. Each graded result includes [gap, population, center x, center y] after every action on those nine boards so the verifier can check the history.

These objectives measure intermediate navigation. A passing result does not imply a full rescue in the native game. The schematic video shows the active markers, destination and current objective. For checkpoint boards the pink dot marks the group centroid and the gold rectangle shows the next checkpoint. The video omits background and obstacles. Software driver and architecture changes can affect numerical trajectories.

## Standard evaluation

Each of the [12 exams](../../tasks/fluidpush/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes 1/12 of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/fluidpush/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all 12 wins, a losing control and recordings without a model call.
