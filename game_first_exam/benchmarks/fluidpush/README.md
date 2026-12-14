# Push Back

[Game release](https://play.js13kgames.com/push-back/). The simulator fetches the published page and verifies its SHA-256. For standalone testing use the container environment with QuickJS and Mesa, set FLUIDPUSH_PATH to an empty directory, then run `python runtime_files.py "$FLUIDPUSH_PATH"`.

The bridge loads the native levels and runs the original GLSL passes through software GLES with a 256-square viewport. It supplies the WebGL calls used by this release. The native green-pixel classification drives the observations. The menu, hints and pointer overlays are omitted. Each action is a fixed drag relative to the current marker centroid. A trial tracks progress toward the goal using a distance threshold and a minimum visible marker count. These are intermediate challenges, not full rescues. The schematic video shows the active markers, target, progress and threshold; it omits background and obstacles. Software driver and architecture changes can affect numerical trajectories.

## Standard evaluation

Each of the [12 exams](../../tasks/fluidpush/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes 1/12 of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/fluidpush/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all 12 wins, a losing control and recordings without a model call.
