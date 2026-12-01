# jericho-trinity-i01-standard

| | |
|---|---|
| Benchmark | Jericho |
| Mode | standard (`game-standard/2.2`) |
| Twin | — (none: Jericho has no privileged mode) |
| Simulator / robot | `jericho` / `game-agent` |
| Family / instance | `trinity` / seed 0 |
| Oracle | `full` |
| Agent time budget | 600 s; tokens: protocol default (docs/protocol/running.md "Official runs") |
| Base image | `docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db` |

## Task
Your last day in London begins in a park. Follow the events that unfold and reach the winning ending. This task uses the [upstream Trinity ROM](https://raw.githubusercontent.com/BYU-PCCL/z-machine-games/bfd7544aa1f50549fc327bd4eb3bc8144bfd80ea/jericho-game-suite/trinity.z4), release 12 / 860926.

## Difficulty
A long narrative adventure with several interconnected settings and puzzles.

## Reference solution
The reference reaches native victory in 610 submitted actions with 100/100 native points. The final blank key in the upstream reference is replaced by `x`, which the same native ending screen accepts. The normal agent environment does not contain the reference.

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
