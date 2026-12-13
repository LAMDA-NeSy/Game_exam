# Sky Isles

These [five exams](../../tasks/skyisles/README.md) use Stanislav Sorokin’s [Sky Isles](https://github.com/stas4000/sky-isles/tree/efdc8a8bc1b76a36222a22f5a211fee859fc84f7) under the [MIT license](UPSTREAM-LICENSE). All start at the same home spawn (0, 0.5, 3.5), with zero chimes lit and no initial motion. Thirty idle title-screen ticks settle the player onto the grass.

| Exam | Objective | Decisions | Reference decisions |
|---|---|---:|---:|
| meadow | Land on meadow grass | 125 | 26 |
| sun | Ring the first note | 225 | 62 |
| leaf | Ring the first two in sequence | 435 | 176 |
| harmony | Open the portal with all five | 790 | 446 |
| stars | Open and cross the portal with no wrong notes or respawns | 610 | 464 |

The reference routes use the public controls. In the longer routes the player revisits Lookout, glides to Koi, launches toward Crystal and returns to Meadow. No boosts, checkpoints, starting notes or debug actions are granted. Each reference route finishes with zero falls. The final exam tightens the action budget and ends on the first wrong note or fall. Once the portal is open, repeated notes are harmless replays. The other four retain ordinary respawns and mural resets.

A comparison with the pinned upstream modules and inert presentation callbacks covered the five reference routes and the loss control. Position, motion, note progress and portal state matched across 1,299 decisions.

## Engine and fidelity

`native.mjs` combines the original movement, RNG and chime puzzle modules with headless extracts from the player, islands, bridges, chimes, portal and main modules. Each source section is marked. The player uses the original Three.js raycasts, changing plank transforms, pad cooldowns, coyote time, double jumps, air control, glide, respawn and portal travel. The headless build removes character drawing, sound, camera animation and decorative geometry, retains decorative RNG draws for bridge generation, and labels support surfaces. Collision geometry and launch strengths are unchanged.

`engine.mjs` replaces variable render timing with a fixed 60 Hz clock. It refreshes the mesh transforms previously updated by rendering. One decision holds one of 16 compass headings or no steering for six ticks. Pressing jump applies one edge, holding it allows gliding, and interaction follows the keyboard proximity rule. It omits touch taps and camera control. The first exam tests ground contact at the end of a decision. Portal proximity is evaluated on every tick. The native scene generator uses the original fixed seed 20260718 for all instances. The suite seed identifies the frozen benchmark configuration.

Agents receive symbolic coordinates and map landmarks in place of the WebGL view. The observation includes the mural order visible on the starting island. Serialized coordinates use eight decimals. Live motion uses full precision. The replay is a schematic view of the live state, with one frame per decision plus startup. The trusted verifier checks contact distances, note sequence, portal entry, destination, timing and binary outcome from sealed evidence. It does not re-simulate the whole trajectory.

## Local dependencies

Use Node.js 18 or later and the packages in `requirements.txt`. From the benchmark directory run the following to install the original Three.js 0.179.1 core and license outside the checkout. The installer verifies the SHA-512 recorded in the upstream npm lockfile. An optional second argument selects an already downloaded package archive.

```sh
python install_three.py "$HOME/.cache/skyisles"
export SKYISLES_THREE="$HOME/.cache/skyisles/three.core.mjs"
```

Docker runs the installer at build time and loads the module from `/srv`. Gameplay requires no online service.

## Standard evaluation

Each of the [five exams](../../tasks/skyisles/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes one fifth of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/skyisles/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all five wins, a losing control and recordings without a model call.
