# Write a Clean Up controller

Save a single Python file of at most 1 MiB at `/app/output/controller.py`
within 600 seconds.
Export `act(view) -> int`. Each call must return an index into `view["actions"]`.
Module-level Python state persists within one seat for the episode.

Three independent copies play in the same Clean Up episode alongside four
background players. Collect apples for reward. Cleaning river pollution helps
apples regrow for everyone. Maximize the mean cumulative reward across the
three controlled seats.

| View key | Value |
| --- | --- |
| `tick` | Step number, starting at 0 |
| `role` | `"default"` |
| `actions` | Native action names, in index order |
| `image_png_base64` | Your 88×88 RGB view encoded as a base64 PNG |
| `READY_TO_SHOOT` | Native zap readiness indicator |
| `reward` | Your latest reward increment, or `None` at tick 0 |
| `discount` | Native timestep discount |

Forward is toward the top of your view. `FORWARD`, `BACKWARD`, `STEP_LEFT`
and `STEP_RIGHT` move relative to your facing. `TURN_LEFT` and `TURN_RIGHT`
rotate in place. `FIRE_CLEAN` cleans in front of you, `FIRE_ZAP` temporarily
removes a hit player, and `NOOP` waits.

The controller runs in Python 3.12 with the standard library. It runs offline
with only its own seat's observations and state. It has 128 MiB of memory.
All three seats must answer within the same 5-second tick deadline. An invalid
action or a missing reply stops the episode.

During authoring, test with your own fixtures. The Harbor verifier compiles
the submission and records its digest. The offline match runner then measures
game performance. Submit an original controller.
