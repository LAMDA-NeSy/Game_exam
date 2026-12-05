# Soccer Arena · Live match against a fixed opponent

**Task.** Coach one team of eleven players in a live, scored Soccer Arena match. Read match feedback and update your JavaScript brain while the clock is running. At kickoff your team uses the upstream starting brain. Your opponent uses a fixed policy.

## Rules

- **The match starts when your agent session starts.** There is no practice match or reset. The game advances while you think, write code, or use tools. A full match has 90 game minutes, with five real minutes of match time per half plus native stoppages.
- **Update your own team.** Submit a complete UTF-8 JavaScript file of at most 65,536 bytes that defines `function decide(view)`. An optional `init(info)` runs on load. An optional `migrate(oldState)` can carry state across a hot update. The brain has access to the public game view and returns player orders. Use a self-contained script without imports, filesystem, or network.
- **Wait for acceptance.** The trusted service validates each update in an isolated native smoke test and switches to an accepted version at a decision tick. Updates must be at least five simulation seconds apart. Your current brain continues during validation, and a rejected edit leaves it in place. The native rollback rules apply if a live brain fails. Your last active brain continues if you finish your session early.
- Use the full Brain API at `/app/soccer/kit/ARENA_BRAIN_API.md`. The server exposes your team's digest and current code.

## Scoring

Your score for this match is **your team's xG minus the opponent's xG** at full time. The result also records actual goals and win, draw, or loss. A full formal series uses seven seeds, with two fresh home trials and two fresh away trials per seed. It averages four match scores within each seed and then averages all seven seed scores. Each match starts a fresh Agent session.

## Client (`arena-live`)

```bash
arena-live status                 # seconds left and whether the match is over
arena-live digest                 # your team's match statistics and recent incidents
arena-live brain > /tmp/live.json # source of your currently active brain
python3 -c 'import json; print(json.load(open("/tmp/live.json"))["code"])' > /tmp/brain.js
# Edit /tmp/brain.js, then submit when ready.
# arena-live submit /tmp/brain.js --notes "Explain the change"
```

The engine advances at 60 Hz and asks for `decide(view)` at 10 Hz. Positions are in metres and your team always attacks toward positive x. The view includes both teams, ball, possession, score, and set pieces. Return orders keyed by your players' IDs (0–10). For example, `{7: {type: "moveTo", x: 10, z: -5}}` moves player 7. The built-in AI handles players without usable orders. Normal decisions have 20 ms and the first five calls after each load have 100 ms each. Return at most 8 KiB of JSON orders.

## External material
You may install packages you need (pip, apt), and you may read anything installed in your container, the simulator's and this benchmark's own source code included. Please solve the task yourself: do not search the web for, or download, a ready-made solution to it, such as published or reference solutions, recorded demonstrations, or policies trained for it. This is an honour rule; trials are reviewed. The network reaches your model's API and the package registries (PyPI, Debian / Ubuntu archives) only.

## Resources
Your container: **2 CPUs**, **2 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 900 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

The native match starts with your agent session and keeps running while you work. Use `arena-live status` for the match clock. Submit your final live update before full time.
