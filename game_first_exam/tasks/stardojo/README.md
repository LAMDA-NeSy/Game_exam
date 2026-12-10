# StarDojo-Lite

The `stardojo-lite` evaluation suite contains all 100 tasks from the five upstream Lite YAML files. Each task has one frozen starting instance and runs in Game Exam's standard mode. Select the full suite for a complete StarDojo-Lite score.

## Scoring and limits

| Upstream difficulty | Tasks | Accepted actions per task | Agent wall clock per task |
|---|---:|---:|---:|
| Easy | 56 | 30 | 900 s |
| Medium | 27 | 50 | 900 s |
| Hard | 17 | 200 | 900 s |

Each task's [suite entry](../../../configs/game_suites/stardojo-lite.toml) points to its task directory. The per-task README records both limits. The verifier's `instance.json` declares `difficulty` and `max_steps`, and `task.toml` declares the Harbor agent timeout.

- **1 point** when the upstream task evaluator registers completion. Completion on the last allowed action earns 1 point.
- **0 points** for a valid episode that stops without completion, including an agent exit, action-limit stop or wall-clock stop. Native progress quantities are recorded for review.
- An environment, infrastructure or evidence failure is unscored. Keep its evidence and replace an invalid attempt from the same frozen start. Use one valid attempt for each task.

The simple average across the 100 tasks is the pass rate. GameRecords also reports the framework's complete family macro score, the unweighted mean of the success rates for combat (12 tasks), crafting (14), exploration (28), farming (21) and social (25). A complete suite score requires a valid result for every task.

The agent has one episode with no reset. Each accepted public command uses one action even if the game does not change. Reading an observation or the spec is free of action cost. The game pauses between commands. Harbor waits for the simulator to start before the agent runs. The 900-second agent limit includes planning, tool execution and any waiting during that session. The simulator exposes a separate countdown from the first observation or accepted action. Its `time_left_s` can therefore differ from the agent deadline.

## Prepare licensed assets

Provide a licensed Linux Stardew Valley **1.6.15 build 24356** installation with **SMAPI 4.5.2**. The tested Steam depot is `413153`, manifest `6005910083361727734`. The simulator starts without a Steam client or account login. Game files and the compiled mod are kept outside the repository.

From the repository root, use the .NET 6 SDK to build StarDojoMod and prepare the runtime directory.

```bash
python scripts/prepare_stardojo_assets.py /path/to/stardew-with-smapi /absolute/path/to/stardojo-assets
export RCB_STARDOJO_ASSETS=/absolute/path/to/stardojo-assets

harbor run --game-suite stardojo-lite --standard --list
harbor run --game-suite stardojo-lite --standard -c configs/harbor/codex-deepseek.json \
  --allow-agent-host api.deepseek.com \
  --plugin game_harbor:GameRecords --job-name stardojo-lite
```

The asset directory must be readable by the Docker daemon. Only the simulator mounts it, read-only. Static suite validation works without the licensed assets. Re-run the asset preparation script with a new destination after updating the mod.

## Evaluation isolation

Both the agent container baseline and the agent phase use the repository's [egress allowlist](../../../scripts/set_agent_egress.py). GitHub and general web access are outside it. For DeepSeek, the command above adds the provider host during the agent phase. Use model-only credentials and disable web search, connectors and remote tools in the chosen agent profile. Use Harbor's separate, offline verifier.

The reference traces and frozen starts are public repository material for reproduction. Keep them out of the agent's image, mounts and prompt. The allowlist reduces direct retrieval during play. A fixed public suite can still be familiar from pretraining or prior runs.

The public observation profile changed to `local-rgb-v2` in suite 1.4.0. Earlier results keep their recorded profile and egress.

## Agent interface and evidence

Harbor's native coding agent uses `/app/game_client.py`. Each observation contains the original 1280 × 720 game screen, player and inventory information, nearby tiles and the current menu. The task instructions define the public actions, coordinates, menu selection and stopping conditions. The vanilla mine elevator, carpenter, livestock, journal, bulletin board, kitchen, geode and letter menu handlers receive screen clicks through the standard interface. Task setup, world state and the native evaluator stay inside the simulator. SMAPI communicates over a Unix-domain socket in the simulator's private episode directory. The public service accepts the declared game commands and returns selected observation fields. Local tile labels exclude internal map properties, warp destinations and placement checks. NPC names exclude exact friendship and interaction flags. Dialogue responses carry their displayed text.

The initial fingerprint binds the upstream save bytes, setup commands and supported engine build. Native randomness can vary a replay. The simulator keeps native scoring rules. It supplies the progression data required by story and Joja evaluators, and omits quests the game has marked for removal after reward collection. Before pausing for an observation, it allows an in-progress native location change to settle. A transition that exceeds the bounded wait produces an environment error with the relevant state in the mod log.

The simulator records the starting screen and one frame for each accepted action in the native 2D `replay.mp4`. Harbor collects `episode.jsonl`, `recording.json`, `final.json`, `stardojo-game.log` and `stardojo-mod.log`. The separate verifier reads sealed simulator evidence. Bundled reference traces in `solution/` are for evaluator checks.

Source revisions and licenses are recorded in [vendor/SOURCE.json](../../benchmarks/stardojo/vendor/SOURCE.json). See the [Game Exam framework](../../../docs/game_framework.md) for runner and reporting details.
