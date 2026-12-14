# Soccer Arena

Agent duel is the primary assessment. Two independent native Harbor jobs each allow 30 minutes for writing, practice and submission. The trusted coordinator seals both JavaScript brains and runs the official series with fresh strategy workers. The public practice kit supports short games, accelerated full matches, the supplied opponent and self-play.

The fixed-opponent task is an auxiliary real-time assessment based on the upstream live-coding mode. A fresh Harbor agent starts each official match, with the upstream starting brain on its own team. The match starts when Harbor invokes the agent and runs while it reads the native digest, edits code and submits updates through `arena-live`. The agent container has the Brain API and a team-scoped socket client. The host referee retains the simulator, opponent, and replay. Accepted strategies, state migration, and rollback run at native decision ticks. The referee uses a separate network-disabled container for native update validation.

Both series use seven seeds and four legs per seed, with two home and two away. Matches use the original wall-clock cadence and stoppages, including 300 timed seconds per half. The primary score averages full-precision xG difference across each seed's four legs, then across all seven seeds. Results include the match seed, seat, repetition and replay hash.

Install the Game Exam package in a Python 3.12 environment for Harbor 0.23.0. Use Docker with Compose and the containerd image store to resolve the locally built files image. The coordinator requires Node.js 22.23.4 on the host (`--node` can point to its executable).

```bash
python scripts/run_soccer.py agent-duel --profile-a configs/harbor/oracle.json --profile-b configs/harbor/oracle.json --output /path/to/event-ab
python scripts/run_soccer.py vs-baseline --profile-a configs/harbor/oracle.json --output /path/to/event-a
```

Use `--smoke` for the first original-length home/away pair. Use `--referee-docker-host` to give the trusted referee its own Docker daemon. With a nested Harbor daemon, set `SOCCER_SOCKET_ROOT` to a short shared path visible by the same name to the agent daemon and host. Keep job results outside this repository.

The fixed opponent in `kit/fixed_opponent.js` uses the public Brain API and native team AI. The same source is available in the duel's practice kit. The vendored MIT-licensed engine, roster and starting brain come from the upstream commit in `SOURCE.json`. All JavaScript policies use bounded JSON with network-disabled read-only Docker containers. The coordinator captures live version hashes and official replays on the trusted side.
