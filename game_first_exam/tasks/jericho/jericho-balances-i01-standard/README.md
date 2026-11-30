# jericho-balances-i01-standard

| | |
|---|---|
| Benchmark | Jericho |
| Mode | standard (`game-standard/2.2`) |
| Twin | — (none: Jericho has no privileged mode) |
| Simulator / robot | `jericho` / `game-agent` |
| Family / instance | `balances` / seed 0 |
| Oracle | `partial` — solution/actions.json reaches native victory and 50 of 51 possible points. |
| Agent time budget | 600 s; tokens: protocol default (docs/protocol/running.md "Official runs") |
| Base image | `docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db` |

## Task
You are a spellcaster in a world thrown out of balance after the Great Change. Explore, learn how the magic works, and restore balance. This task uses [Balances](https://www.ifarchive.org/if-archive/games/zcode/Balances.z5) by Graham Nelson, release 5 / 961216.

## Difficulty
A fantasy puzzle adventure built around spell mechanics and exploration.

## Reference solution
The upstream Jericho reference wins in 122 submitted actions and scores 50/51. The normal agent environment does not contain the reference.

## Verification
The separate verifier grades the trusted live final. See the [benchmark notes](../README.md) for the source, seed and metric semantics.

## Resources
Caps per container (PROTOCOL §6).

| Container | CPUs | Memory | Processes | GPU memory | Disk |
|---|---|---|---|---|---|
| `main` (the agent's) | 1 | 1 GiB | 256 | no GPU | 2 GiB |
| `sim` | 1 | 1 GiB | 128 | no GPU | — |
| verifier (as `main`) | 1 | 1 GiB | no cap | no GPU | 2 GiB |

- GPU: not needed.
