# Wander

[Wander, js13kGames 2018](https://play.js13kgames.com/wander/). Run `python runtime_files.py "$HOOKWANDER_PATH"` in this directory with an empty target directory, Node.js and the Python requirements installed. The Docker build fetches the same published page. Startup verifies its SHA-256 digest. The game code and art stay outside the source tree.

There is one continuous course. Each exam places a stationary player at one of its native crystal checkpoints on a fixed terrain seed. The objectives cover all seven subsequent crystals and selected intermediate landings. Some require multiple contacts, a remaining charge threshold or a limit on casts. Reference routes range from five to 66 decisions.

The bridge drives the original movement, gravity, collision, ray intersection, tether flight, energy and checkpoint updates at 60 Hz. Each decision covers 18 frames. Absolute bearings and aiming at island origins or upper sections stand in for mouse movements. Native rays may hit intervening structures. The first fall ends the exam even though the game would let the player respawn. The harness tracks contacts and casts. Audio, cosmetics and WebGL rendering are omitted.

The observation gives numerical state and bounding boxes. Videos use a schematic top-down map and an elevation view near the player's depth. Orange marks the player, gold marks objectives and the cable, and green marks visited terrain. Map labels use the same zero-based IDs as the observation.

## Standard evaluation

Each of the [12 exams](../../tasks/hookwander/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes 1/12 of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/hookwander/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all 12 wins, a losing control and recordings without a model call.
