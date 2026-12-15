# crowds-threshold-i01-standard

| | |
|---|---|
| Benchmark | The Wisdom and/or Madness of Crowds |
| Mode | standard (`game-standard/2.2`) |
| Twin | — (none: The Wisdom and/or Madness of Crowds has no privileged mode, PROTOCOL §2) |
| Simulator / robot | `crowds` / `game-agent` |
| Family / instance | `threshold` / seed 41608 |
| Oracle | `full` |
| Agent time budget | 180 s; tokens: protocol default (docs/protocol/running.md "Official runs") |
| Base image | `docker.io/library/python:3.12.10-slim-bookworm@sha256:fd95fa221297a88e1cf49c55ec1828edd7c5a428187e67b5d1805692d11588db` |

## Task
Activate up to 27 of 85 eligible people at round zero. Reach the prescribed audience without activating protected people. Meet every target across 12 cases on one network of 109 people.

## Difficulty
Up to 30 decisions. Use one selection for all cases. People are numbered from zero. The public observation provides the original undirected `edges`, candidate `options` and per-case conditions. Each option gives a person ID to add to every case's initial active set. Repeated activation has no extra effect.

Start from each case's `active` set. At each simultaneous round an inactive person with at least one neighbor adopts if the fraction of active neighbors is at least `fraction[0] / fraction[1]`. Adoption is permanent. Stop at stability or after `deadline` rounds. A case passes if all `required` people are active and all `protected` people are inactive. The score is the fraction of complete cases passed.

Use `pick N` to toggle option index N from 0 to 84. This is the index in `options`. The selection `chosen` starts empty. Selecting beyond `budget` consumes a decision without changing it. Submit once with `run` to evaluate the entire plan and end the episode. Without submission the score is zero. Full credit requires passing every case.

## Reference solution
The oracle uses the public client. The isolated verifier checks the result against native metrics.

## Verification
See `tests/grade.py`.

## Resources
Caps per container (PROTOCOL §6).

| Container | CPUs | Memory | Processes | GPU memory | Disk |
|---|---|---|---|---|---|
| `main` (the agent's) | 1 | 1 GiB | 256 | no GPU | 2 GiB |
| `sim` | 1 | 1 GiB | 128 | no GPU | — |
| verifier (as `main`) | 1 | 1 GiB | no cap | no GPU | 2 GiB |

- GPU: not needed.
