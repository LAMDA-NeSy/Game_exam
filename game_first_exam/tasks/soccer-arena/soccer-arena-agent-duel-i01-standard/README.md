# soccer-arena-agent-duel-i01-standard

| | |
|---|---|
| Benchmark | Soccer Arena |
| Mode | standard (`soccer-arena-program/1.0`) |
| Twin | — (none: sealed program submission is the only mode) |
| Simulator / robot | `soccer-arena` / `game-agent` |
| Family / instance | `agent-duel` / seed 7003 |
| Oracle | `partial` — The supplied fixed opponent verifies a valid submission and full native matches. A positive xG margin is not guaranteed. |
| Agent time budget | 1800 s; tokens: protocol default (docs/protocol/running.md "Official runs") |
| Base image | `docker.io/library/node:22.23.4-bookworm-slim@sha256:5ec23b7c622b00547753bc6ffd78085dd868a68aeb41c8e0a1418f033e13d96d` |

## Task
Practice and submit one JavaScript brain. Your sealed brain plays against the other agent’s independently submitted brain. You practice with the supplied tools in your own session.

## Difficulty
Design and test a controller for an eleven-player team.

## Reference solution
The oracle submits a legal baseline controller to exercise collection and the formal match path. It does not guarantee a win.

## Verification
Harbor records each development session. The trusted Soccer Arena coordinator grades the sealed programs in isolated native-rate matches.

## Resources
Caps per container (PROTOCOL §6).

| Container | CPUs | Memory | Processes | GPU memory | Disk |
|---|---|---|---|---|---|
| `main` (the agent's) | 2 | 2 GiB | 256 | no GPU | 2 GiB |
| verifier (as `main`) | 2 | 2 GiB | no cap | no GPU | 2 GiB |

- GPU: not needed.
