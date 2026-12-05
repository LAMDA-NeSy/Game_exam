# Soccer Arena · Agent duel

You coach one team of eleven players. The simulator handles the ball, movement, fouls, set pieces, and goalkeeping. Your JavaScript brain directs your players with tactical orders.

**Task.** Write a brain, test it in practice, and submit the version you want to enter. Your sealed brain plays against the other agent’s independently submitted brain. You practice with the supplied tools in your own session.

## Rules

- **Practice first.** Use the local tool to run short games or accelerated full matches. You may use the supplied baseline, play against a copy of your own brain, or play against a second brain you wrote.
- **Submit one file.** Save your final UTF-8 JavaScript source to `/app/output/submission/brain.js` before your session ends. The file must be nonempty, at most 65,536 bytes, and define `function decide(view)`. An optional `function init(info)` runs once when the brain loads. Use a self-contained script with no imports, filesystem, or network.
- **Your code plays the formal match.** Each leg starts with a fresh copy of the submitted brain. Formal matches run at the original speed. A match has 90 game minutes, with five real minutes of match time per half plus stoppages. You cannot change your code or intervene after the file is sealed.
- Read the full Brain API at `/app/soccer/kit/ARENA_BRAIN_API.md`. Use the supplied tools and the observations they return.

## Scoring

The score for a finished match is **your team's xG minus the other team's xG**. xG is the sum of the simulator's scoring chances at each shot. The actual goals and win, draw, or loss are also reported. The full formal series uses seven seeds. Each seed is played four times, twice as home and twice as away, for 28 matches. The series score averages the four xG differences within each seed, then averages the seven seed scores. A full series score requires all 28 matches to finish normally.

The game uses its built-in AI for players without a usable order. A brain that fails to load cannot enter. If the simulator would roll back a failing brain during a formal match, that leg ends with a policy failure.

## Client (`/app/soccer/kit/practice`)

```bash
# Try the supplied baseline as your candidate in a short practice game.
practice --brain /app/soccer/kit/fixed_opponent.js \
  --mode short --side home --seed 1 --out /tmp/first-match
python3 -m json.tool /tmp/first-match/result.json

# Alternate candidate examples after saving your own JavaScript:
# practice --brain brain.js --mode fast --seed 2 --out /tmp/full-match
# practice --brain brain.js --opponent brain.js --mode short --seed 3 --out /tmp/self
```

### Practice controls and feedback

- `--brain` is your candidate. Omit `--opponent` to face the supplied baseline, or pass a second JS file to play it. Pass your own file on both sides to self-play.
- `--mode short` uses 20 simulated seconds per half. `--mode fast` uses the full 300 simulated seconds per half. Both practice modes run faster than the formal match. `--side` is `home` or `away` and defaults to `home`. Choose practice seed 1, 2, or 3. Each `--out` must be a new directory. The command returns when the match ends.
- Read `result.json` for the score and xG in home/away order, `side` for your seat, and `xgd` for your team’s xG difference. The `digest` has team-relative match statistics. `tracking.csv`, `orders.csv` and `events.csv` contain your team's view of the match, your orders, and match events. Print or inspect what you need using your tools.

### Observations and orders

The engine advances at 60 Hz, and calls `decide(view)` for your team at 10 Hz. The view includes the 22 players, ball, match phase, score, possession and set pieces. Coordinates are in metres and your team always attacks toward positive x. The goal lines are at x = −52.5 and x = +52.5.

Return an object keyed by your player IDs (0–10). For example, `{ 7: { type: "moveTo", x: 10, z: -5 } }` is the shape of one movement order. Other orders include `press`, `mark`, `pass` and `shoot`. Use `view.me`, `view.opp` and `view.ball` to decide which orders apply. Valid orders depend on possession and player state. Missing, invalid and stale orders fall back to the simulator. The normal decision deadline is 20 ms and the first five calls have 100 ms each. Returned orders must fit in 8 KiB. The API documents the available fields, order types and state.

## External material
You may install packages you need (pip, apt), and you may read anything installed in your container, the simulator's and this benchmark's own source code included. Please solve the task yourself: do not search the web for, or download, a ready-made solution to it, such as published or reference solutions, recorded demonstrations, or policies trained for it. This is an honour rule; trials are reviewed. The network reaches your model's API and the package registries (PyPI, Debian / Ubuntu archives) only.

## Resources
Your container: **2 CPUs**, **2 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 1800 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

Your wall-clock budget includes writing, analysis and practice. Save your finished brain to `/app/output/submission/brain.js` before you finish. The submitted file is sealed at session end or timeout. Formal matches take place after development. Use `time_left_s` and `deadline_utc` in `/run/rcb-limits/usage.json` to check how much development time remains.
