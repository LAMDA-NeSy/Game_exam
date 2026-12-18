# Driftline

Each standard task gives the agent 30 minutes of image-based practice followed by one fresh timed lap. Submit a control sequence or a JavaScript controller. The two tracks use the same car and a 100 Hz simulation.

| Task | Ordered checkpoints | Oracle time |
|---|---:|---:|
| [Crossover](driftline-crossover-i01-standard/README.md) | 4 | 53.29 s |
| [Showcase](driftline-showcase-i01-standard/README.md) | 7 | 82.25 s |

The leaderboard first compares the mean of the two valid progress fractions, then the lower total race time. An unfinished lap keeps its progress and counts 180 seconds. A missing submission scores zero progress and counts 180 seconds. Both trials must be valid. Identical results tie.

```sh
harbor run --game-suite driftline --standard --list
harbor run --game-suite driftline --standard -c configs/harbor/oracle.json --plugin game_harbor:GameRecords --job-name driftline-oracle
python scripts/driftline_leaderboard.py jobs/driftline-oracle
```

The oracle is a validation control. For scored jobs, use one complete job per agent/model. See [the integration notes](../../benchmarks/driftline/README.md) for full ranking, provenance and offline 3D replay instructions.
