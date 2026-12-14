# Backorder Storehouse

The image fetches the [browser release](https://play.js13kgames.com/backorder-storehouse/) and checks its SHA-256 digest. For local tests, install Node and the Python requirements, set SORTDOCK_PATH to an empty directory and run `python runtime_files.py "$SORTDOCK_PATH"` from this directory.

The bridge runs the original parcel generation, level setup, selection, dock handlers and timer with fixed random streams. A minimal event and attribute host replaces A-Frame, disables sound and lets the agent focus a rack directly instead of navigating in VR. Each action spends a simulated second. The last delivery stops the native clock immediately. Replays use a schematic rack and queue view.

## Exam progression

Levels 1 and 2 retain the native first-in, first-out rule. The agent sees one rack and a four-order preview. Only the first order can ship. These two scenarios use the original rack-scanning reference routes.

The ten other scenarios use **an adapter scheduling variant**. They cover native levels 3 through 9 and three additional fixed manifests on level 9. They expose the full stock locations and timing windows so the agent can plan before moving. Any of the four visible labels may be requested. The bridge temporarily promotes the requested visible order to the front for one native dock click. The native handler checks its ID, label and country, modifies the score and consumes a successful order. A rejection restores the original queue. Other orders keep their relative order.

The adapter counts actual rack changes, with rack 0 as the starting location. Refocusing the current rack can be used to wait. Selecting a different rack while holding a parcel preserves the parcel, so the next pickup rack can be reached before dispatch. `queue` tests route planning. `customs` adds per-order shipping windows. From `freight` onward, repeated use of each country dock also requires spacing. The three extra manifests add scheduled closures. All bounds refer to inclusive action numbers starting at 1. Wall-clock time for the agent is separate. A violation permanently rules out success, even if the player earns the maximum native score.

## Reference routes and validation

The reference search tracks the four eligible orders, current rack, action count, number of rack changes and the next available time for each country. For each possible next parcel it accounts for a move if needed, a pick and a dispatch. It waits until the window opens and the dock is available. The search discards routes that miss a deadline or exceed the movement budget. It keeps non-dominated time and movement costs for equivalent states. Each saved route uses public actions only.

The verifier checks the native outcome, the ordered dispatch log and the published scheduling bounds. It tracks feasible rack positions and switch counts at each dispatch, including movement while carrying a parcel. It also checks that the remaining actions can account for any wrong dock clicks, which require a parcel in hand. Native tests include rejection rollback, the four-order limit, a perfect native score that fails the movement objective, and checks on both sides of timing boundaries.

## Standard evaluation

Each of the [12 exams](../../tasks/sortdock/README.md) starts independently with seed 42. One point requires the full objective by the final permitted action and within the time budget. Each exam contributes 1/12 of the suite score. The standard agent timer starts when the session begins. The simulator also checks time from its first observation or action. Agent setup, image build and post-run verification are outside the agent budget.

Run `bash game_first_exam/tests/benchmarks/sortdock/verify_harbor.command` with the project Harbor environment active and Docker running. This checks all 12 wins, a losing control and recordings without a model call.
