# LLM Racing · Six-circuit championship

Write a driver that sets a valid flying lap on as many circuits as possible. You control throttle, brake and steering for a single open-wheel car.

## Rules

- Use the practice client on Monaco, Silverstone and Portimão. Each `practice` call starts a fresh flying lap. Run as many laps and short checks as fit in the development time.
- Submit a self-contained JavaScript ES module at `/app/output/driver.js`. The limit is 256 KiB of UTF-8 source. The supplied starter is already at that path. A missing, empty or byte-identical starter submission receives no entry.
- The official run uses one frozen file. The official order is Monaco, Silverstone, Portimão, Barcelona, Spa and proto-ring. Each circuit runs once, with a fresh driver and no reset.
- If the agent session ends abnormally, a modified final file that has never finished a clean practice lap may be replaced by the most recent clean practice version. A clean lap has zero off-track events and zero ECU strikes.

## Scoring

Timing starts when the car crosses the line after the common run-up. Pass the two sector checkpoints in order and cross the finish line within 300 simulated seconds after the start. The lap is deleted if the car's centre goes more than half a car width beyond the white line. A deleted lap, retirement or timeout gives no valid time for that circuit.

Drivers rank first by how many circuits they complete with a valid lap. Among drivers with the same valid circuit count, a lower average valid lap time ranks higher. A driver without a valid lap has no average time. Practice and development time do not affect ranking.

## Client (`/app/kit/racing.py`)

```sh
python3 /app/kit/racing.py status                                  # time_left_s and practice_used
python3 /app/kit/racing.py validate silverstone --out /app/check   # up to 10 simulated seconds after the line
python3 /app/kit/racing.py practice silverstone --out /app/lap     # one flying-lap attempt
```

Both driving commands read `/app/output/driver.js` by default. Inspect `summary.json` and `log.txt` in the chosen output directory. In the summary, `classification[0].status` is the session result and `classification[0].lapTime` is the valid lap time in seconds or `null`. A full practice run also writes `telemetry.csv`. A short check does not increment `practice_used`.

### Observations and controls

Your module may export `init(track, car)`. It runs once per circuit and receives that circuit's ID, centreline samples, widths and sector positions, plus public car parameters. Your required `step(telemetry)` receives position, speed and other telemetry at 50 Hz in QuickJS. Return `{ throttle, brake, steer }`, with throttle and brake in [0, 1] and steer in [-1, 1]. Positive steer turns left. See `/app/kit/driver.d.ts` and `/app/kit/DRIVER_SPEC.md` for fields, units and limits. Use the client commands above to run the module.

## External material
You may use the supplied starter, the driving kit, the listed practice circuits and the practice service. For each official circuit, your frozen driver may use the inputs supplied to its callbacks. Use no outside drivers, reference replays, external search tools or other task-specific materials. Do not seek track files outside the supplied kit, private simulator state, verifier data or other trial artifacts. The trial allows the configured model API only.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 1800 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

Harbor times development and practice together. Check status for remaining wall time. Save /app/output/driver.js before the cutoff. Official laps run after collection.
