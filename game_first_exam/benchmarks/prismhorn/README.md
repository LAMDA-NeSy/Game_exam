# PRISMHORN

This suite uses the first wave of [PRISMHORN by Core Systems Asset Factory](https://github.com/onefreeman1337/prismhorn-js13k). The [browser release](https://csaf.itch.io/prismhorn) uses the same fan of light. The sun drifts, so keeping one band on a target can sweep another across a neighbouring object. GROW can strengthen the very blight the player is trying to remove. Flaring amplifies all three bands and consumes vigour.

## External dependency and licence

The game is [MIT licensed](https://github.com/onefreeman1337/prismhorn-js13k/blob/40791ac9895486bedf8d0ab09104828d2421d83d/Product_Release/LICENSE.txt), copyright 2026 Core Systems Asset Factory. During simulator construction, `runtime_files.py` downloads the [pinned source archive](https://github.com/onefreeman1337/prismhorn-js13k/tree/40791ac9895486bedf8d0ab09104828d2421d83d) from GitHub codeload and verifies its SHA-256 before reading any member. The installer keeps only the unmodified release script and its licence notice. The driver checks both digests again before launching Node. No game source, artwork or audio is bundled with the benchmark. A failed download or checksum mismatch is a setup failure.

Docker prepares this dependency. To run on the host, install Node.js 18 or later and the packages in `requirements.txt`. From this directory, populate a dedicated external cache and keep the variable set when running tests.

```sh
export PRISMHORN_PATH="$HOME/.cache/prismhorn"
python runtime_files.py "$PRISMHORN_PATH"
```

## Native execution

Each episode starts a fresh process with empty in-memory browser storage. The bridge uses the author's headless test interface to enter the valley, step the native simulation and read state. It dispatches keyboard events to the original handlers. Canvas operations are inert, but the native backdrop routine runs so that its random draws occur in their original order. The game seeds each valley internally by wave number. Benchmark seed 42 controls the separate random draws for silent flare effects. There are no state edits, practice runs or saved upgrades.

One decision advances 15 native ticks at 60 Hz. A tap releases the directional keys after tick three. Fan width and flare keys stay down for the full decision. The native floating-point countdown crosses zero one tick after 35 seconds, so the last play action stops on tick 2101. The Prism accepts one purchase attempt per decision. The session ends on satisfying the objective or exhausting a budget. It does not continue to another wave.

## Progression

| Exam | Skill | Reference outcome | Decisions used / allowed |
|---|---|---|---:|
| sprout | Track the green band | 1 bloom, 1.00 vigour | 10 / 24 |
| orchard | Re-aim after reseeding | 4 blooms, 0.66 vigour | 18 / 44 |
| sentinel | Intercept moving blights with the red band | 4 blights, 0.32 vigour | 63 / 88 |
| shepherd | Balance both objectives with little flare | 8 blooms and 4 blights, 1.00 vigour | 81 / 108 |
| spectrum | Finance three purchases in a single wave | 15 blooms, 10 blights, 183 Light before spending 165 | 144 / 149 |

For spectrum the two minimum counts alone need not pay for the purchases. More blooms or blights can close the gap. The isolated verifier checks the wave clock, vigour expenditure, native light gains per paying action, clear bonus, unlocked bands, upgrade costs and remaining balance. Each award row records decision number, newly popped blooms, newly defeated blights and total Light gained that decision.

## Observations and recording

The agent receives rounded meter readings and geometry, visible objects, running totals, the current objective and the shop options when the shop is open. Health readings saturate at the original maximum like the visible bars. Future spawn locations, offscreen arrivals, generator state and native debug controls are excluded. Fingerprints include the input history.

The recording is an independent diagram made entirely from those observations. A triangle marks the horn, a dashed box outlines its travel limits, green rosettes mark blooms and diamonds mark blights. Arcs show bloom growth and the short bars show blight health. One frame is recorded before play and one per decision. Playback runs at six frames per second.

## Standard evaluation

Version 2.0.0 sets the agent deadlines to 240 / 220 / 80 / 75 / 70 seconds in exam order. The simulator retains the same challenges, initial states, action caps and win conditions. Wall-clock deadlines include planning, model latency and tool calls. Allow for machine and network differences when comparing results.

Each of the [five exams](../../tasks/prismhorn/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes one fifth of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/prismhorn/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all five wins, a losing control and recordings without a model call.
