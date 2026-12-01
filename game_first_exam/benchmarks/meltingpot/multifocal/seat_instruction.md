# Play one Clean Up seat

Control your seat in the current live match. Collect apples for reward.
Cleaning river pollution helps apples regrow for the group. The match reports
your native cumulative return and the mean among evaluated seats.

```bash
python /app/seat_client.py observe --image /app/output/view.png
python /app/seat_client.py FORWARD --image /app/output/view.png
```

Open the PNG with your image tool. It is your 88×88 egocentric RGB view,
with forward towards the top. The JSON response includes the current `step`,
`done`, your latest reward and the legal actions. `STEP_LEFT` and `STEP_RIGHT`
move sideways, `TURN_LEFT` and `TURN_RIGHT` rotate, and `BACKWARD` moves back.
`FIRE_CLEAN` cleans the river in front of you. `FIRE_ZAP` briefly removes a
hit player. `NOOP` waits for a step.

An action waits until the other seats submit. Read the first view and make a
move before spending time on exploration. Use short scripts for repeating
useful sequences, memory and image processing. Pillow is available to decode
and resize the PNG. From `/app` use
`from seat_client import SeatClient`, then `observe()` and
`step(action, expected_step=view["step"])`. Only the simulator advances the
match. Continue until `done` is true. Submit a valid action within each
decision window shown as `decision_timeout_s`. The match has a 600-second budget once all seats
are ready. Use the local client and general-purpose packages to play.
