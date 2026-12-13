# Native Procgen integration

These tasks run Procgen 0.10.7 through the native Gym3 interface. Each accepted public action maps to one native action index. Observations contain a single 64×64 RGB frame. The native episode boundary keeps the last frame of the evaluated episode and records the native completion flag. Step and wall-clock exhaustion use the shared Game Exam runtime.

The trusted task copies the adapter and schema into the simulator and the metric rules and schema into the isolated verifier. Only a public client is copied into the agent environment. Existing pinned CoinRun dependencies are reused. The released game code, levels and asset generation are provided by the upstream engine.

## Run with Harbor

`harbor run --game-suite procgen-exam --standard --list` lists the main suite. The remaining tasks are in `coinrun`, `procgen-mechanisms` and `procgen-variants`. All four suites use Harbor's standard agent allowlist and independent verifier.

For the repository's DeepSeek profile, allow its API host for the run using Harbor's native option. The frozen task allowlist is shared with the other benchmarks.

```bash
harbor run --game-suite procgen-exam --standard \
  -c configs/harbor/codex-deepseek.json \
  --allow-agent-host api.deepseek.com \
  --plugin game_harbor:GameRecords
```
