# hookwander-relay-i01-standard

| | |
|---|---|
| Benchmark | Wander |
| Mode | standard (`game-standard/2.2`) |
| Twin | — (none: Wander has no privileged mode, PROTOCOL §2) |
| Simulator / robot | `hookwander` / `game-agent` |
| Family / instance | `relay` / seed 42 |
| Oracle | `full` |
| Agent time budget | 100 s; tokens: protocol default (docs/protocol/running.md "Official runs") |
| Base image | `docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db` |

## Task
Start at crystal 0. No falls. Record ground contact with islands 1, 2, 3. Activate crystals 1, 2 in order. Finish standing on island 5. Use at most 1 hook casts. Finish with charge >= 50.

## Difficulty
The decision budget is 31.

## Reference solution
The oracle replays a route through the public client.

## Verification
The verifier checks the sealed episode and the game-specific metrics.

## Resources
Caps per container (PROTOCOL §6).

| Container | CPUs | Memory | Processes | GPU memory | Disk |
|---|---|---|---|---|---|
| `main` (the agent's) | 1 | 1 GiB | 256 | no GPU | 2 GiB |
| `sim` | 1 | 1 GiB | 128 | no GPU | — |
| verifier (as `main`) | 1 | 1 GiB | no cap | no GPU | 2 GiB |

- GPU: not needed.
