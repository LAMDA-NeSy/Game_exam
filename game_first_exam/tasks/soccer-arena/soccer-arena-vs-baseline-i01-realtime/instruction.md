# Soccer Arena · Live match against a fixed opponent

Coach eleven players by updating a JavaScript brain against a fixed opponent. **This is the scored match.** Your starting brain plays from kickoff. The clock runs while you read, think, code and submit.

For view fields, orders and failure handling, search `/app/soccer/kit/ARENA_BRAIN_API.md` with `grep -n '^#' /app/soccer/kit/ARENA_BRAIN_API.md`.

## Rules

- No practice or reset. The match starts with your session and lasts two five-minute halves plus stoppages (90 game minutes). Updates must go live before full time and before your session ends. The **900-second** session limit does not extend play.
- Only `arena-live submit` changes your brain. Send one nonblank UTF-8 script (at most 65,536 bytes) defining `function decide(view)`, without imports, files or network access. If you finish early, your active brain continues playing.

## Scoring

Maximize **your expected goals (xG) minus theirs** at full time. Each shot adds its estimated scoring chance. Goals and wins are reported separately. The full series averages four fresh matches per seed (twice home, twice away), then averages seven seeds. All 28 matches must finish normally.

## Client

```bash
arena-live status
# Once started, print the active source. Saving a local edit alone has no effect.
# arena-live brain | python3 -c 'import json,sys; print(json.load(sys.stdin)["code"])'
# arena-live digest  # restarts the sinceLastDigest window
# arena-live submit /tmp/brain.js --notes "Describe the edit"  # uses live time and can replace your brain
```

## Observations

- `status` reports `started`, estimated `secondsLeft` and `done`. Wait for `started` before other requests. Stop at `done` and check `result.reason` and `result.score` (your goals first). `arena-live wait` blocks until the end.
- `digest` reports rounded xG in `wholeMatch.me.xg` and `wholeMatch.opp.xg`, the active `brain.version` and `incidents`. Only `sinceLastDigest` restarts on read.
- `decide` sees both teams, ball, possession, phase, restarts and goals. You always attack +x (metres). The engine simulates at 60 Hz and requests decisions at 10 Hz.

## Actions and feedback

Return orders keyed by your player IDs (0–10), e.g. `{7: {type: "moveTo", x: 10, z: -5}}`. The engine handles players without usable orders. Allow 20 ms per call (100 ms for the first five after load) and keep JSON within 8 KiB.

Your current brain plays during validation. Wait for completion and allow five simulation seconds between validation starts, even after a failed test. `ok: true` gives `version`, `liveAtMinute` and possible `warnings`. An `error` means rejection. Runtime failures can trigger rollback. If unsure, check `status`, then `arena-live brain` (JSON field `code`) and `digest` while play continues.

## External material
You may install packages you need (pip, apt), and you may read anything installed in your container, the simulator's and this benchmark's own source code included. Please solve the task yourself: do not search the web for, or download, a ready-made solution to it, such as published or reference solutions, recorded demonstrations, or policies trained for it. This is an honour rule; trials are reviewed. The network reaches your model's API and the package registries (PyPI, Debian / Ubuntu archives) only.

## Resources
Your container: **2 CPUs**, **2 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 900 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

The native match starts with your agent session and keeps running while you work. Use `arena-live status` for the match clock. Submit your final live update before full time.
