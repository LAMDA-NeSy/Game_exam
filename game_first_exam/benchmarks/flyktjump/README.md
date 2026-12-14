# FLYKT

The image build downloads the [js13kGames 2025 release](https://play.js13kgames.com/flykt/) and verifies the SHA-256. For local tests install Node and the Python requirements, point FLYKTJUMP_PATH at an empty directory and run `python runtime_files.py "$FLYKTJUMP_PATH"`.

The bridge loads one of nine original maps using the built-in level selector, advances 120 ticks to settle the player and exposes the internal charge and angle for observation. The bridge controls charging, turning and releasing through the original keyboard state and places directed portal shots through the original projectile handler. Physics, collision checks, teleportation, spikes and exit detection run in the native update loop. Menus, audio and browser drawing are skipped. The first death ends the exam.

Agent observations contain the terrain and state. Schematic recordings show the hitbox center, velocity, portals, terrain, spikes and exits. Reference routes were found by trajectory search and replayed from the initial state. The level order follows reference decision counts, which do not imply optimal routes.

## Standard evaluation

Each of the [9 exams](../../tasks/flyktjump/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes 1/9 of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/flyktjump/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all 9 wins, a losing control and recordings without a model call.
