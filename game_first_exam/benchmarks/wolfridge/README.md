# Wolf Ridge Snowboard

These [five exams](../../tasks/wolfridge/README.md) use the single-player snowboard in [Wolf Ridge: Ski & Snowboard by Om Life Games](https://omlifegames.itch.io/wolf-ridge). The [developer's notes](https://omlifegames.itch.io/wolf-ridge/devlog/1797079/wolf-ridge-is-out-a-winter-downhill-game-you-can-play-in-your-browser) describe the four stages. Every run starts with a fresh rider profile on the first slope. Rails earned by playing previous sessions are unavailable.

## Native execution

The simulator build requests the HTML5 release and Three.js from the publisher's public itch.io hosting. `runtime_files.py` checks both SHA-256 hashes. These external dependencies are excluded from the repository and retain their original terms. A cold build requires network access to the upstream release. If the release disappears or changes, setup fails. Do not classify setup errors as a player's loss.

The driver uses the game's own capture clock, keyboard handlers and run state. It sets snowboard mode, disables sound, starts one run and advances the original countdown until play begins. The countdown transition includes the first 1/30 second of motion. The decision clock starts at that point. Each decision advances up to nine frames at 30 Hz. A tap releases Space after one frame. A hold can bridge decisions. The terminal frame ends the command early. The driver keeps the original physics, course generation, damage, trick combinations, pickups, stage progression and automatic recovery. Revive, pause, profile changes, restarts and multiplayer are unavailable.

Node supplies a minimal document, an inert WebGL renderer, a fixed date and a deterministic random stream seeded with 42. The author-provided capture mode disables scheduled browser frames. The headless host also skips two purely visual mesh updates in memory. The native test compares all observed fields on the introductory run with both mesh updates enabled. The observation is structured rider telemetry plus local objects within 90 m ahead, 2 m behind and 23 m of the centreline. Positions use three decimals and the score uses whole metres. Health is rounded down. A hash of the input history distinguishes trajectories with matching telemetry. The recording shows one original diagram per decision plus the initial frame. Distant and pale roadside trees are scenery. The dark obstacles, rider movement and scores come from live telemetry.

## Scoring

The rider must meet all minima on the same decision while upright on snow. Distance is a minimum, so play can continue beyond a stage boundary. Best trick means the largest single banked award including its multiplier. Total points equal whole metres plus ten per coin plus banked trick awards. The final challenge ends on the first action containing a crash even with remaining health. All others retain normal recovery until the native game ends. The isolated verifier checks the run counters, terminal status, score decomposition and thresholds from the sealed episode.

| Exam | Metres | Health | Coins | Best trick | Points | Decisions | Reference |
|---|---:|---:|---:|---:|---:|---:|---:|
| landing | 350 | 1 | 0 | 200 | 0 | 110 | 40 |
| ridge | 650 | 50 | 8 | 400 | 3200 | 135 | 60 |
| forest | 1300 | 60 | 15 | 900 | 12000 | 185 | 118 |
| summit | 1950 | 75 | 17 | 1600 | 22000 | 210 | 147 |
| traverse | 2600 | 100 | 18 | 2000 | 34000 | 235 | 187 |

## Host setup

The standard Docker flow prepares its own dependencies. For standalone local tests use Node.js 18 or later with the Python dependencies in `requirements.txt`. Run these commands from the benchmark directory with an external cache.

```sh
export WOLFRIDGE_PATH="$HOME/.cache/wolfridge"
python runtime_files.py "$WOLFRIDGE_PATH"
```

## Standard evaluation

Version 2.0.0 sets the agent deadlines to 240 / 225 / 100 / 95 / 90 seconds in exam order. The simulator retains the same challenges, initial states, action caps and win conditions. Wall-clock deadlines include planning, model latency and tool calls. Allow for machine and network differences when comparing results.

Each of the [five exams](../../tasks/wolfridge/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes one fifth of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/wolfridge/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all five wins, a losing control and recordings without a model call.
