# StarDojo-Lite

The development suite `stardojo-lite` contains all 100 tasks from the five upstream Lite YAML files. The upstream difficulty labels are 56 easy, 27 medium and 17 hard. The suite uses the upstream 30, 50 and 200 action limits and a provisional 900-second wall clock. A formal scoring subset has yet to be chosen.

Suite version 1.1.0 revises the agent instructions to match the standard task template and documents the public actions, menu indexing and separate clocks. Earlier DeepSeek pilots invoked the upstream environment directly. Those runs used a different prompt and driver from the Harbor coding-agent suite.

The agent sees one 1280 × 720 frame per action and the permitted player, time, menu and nearby-tile fields. The game is paused between actions. Task setup, saves, global progression and native evaluators remain inside the simulator. StarDojoMod binds to loopback inside that container. The Game Exam service exposes the public action grammar and emits sealed evidence for the separate verifier.

The initial digest binds the original save bytes, setup commands and supported build, rather than claiming an identical render or pinning every native random number. Native task completion is the binary primary score. The adapter restores the upstream mod's progression payload for the private scoring path because the released Python evaluators require it for story quests and Joja tasks. The restoration is confined to the mod running in sim.

## Prepare licensed assets

Stardew Valley itself is user-supplied and stays outside the repository. Provide a Linux 1.6.15 build 24356 installation with SMAPI 4.5.2. The Steam manifest tested here is `6005910083361727734` (depot `413153`). The runtime can start without a Steam client.

From the repository root, using the .NET 6 SDK, run:

```bash
python scripts/prepare_stardojo_assets.py /path/to/stardew-with-smapi /absolute/path/to/stardojo-assets
export RCB_STARDOJO_ASSETS=/absolute/path/to/stardojo-assets
harbor run --game-suite stardojo-lite --standard --list
```

The asset directory must be readable by the Docker daemon and is mounted read-only into sim. No asset path is needed for static suite validation. For a scored job, select a native Harbor coding-agent config. The two initial runtime validation tasks include their reference coverage in their own notes. The other tasks include frozen instances and native evaluation rules.

## Full-run validation

Run all 100 tasks at the development cutoff and report per-task completion, stop reason, steps and wall time. The complete headline score averages the five family success rates with equal weight. Keep raw success counts, native quantities and invalid attempts alongside the aggregate. Use one valid attempt per task for the initial baseline. Run any retry of an invalid attempt from the frozen start and preserve the failed attempt.

The standard recorder writes the starting screen and one frame per accepted action to `replay.mp4` with `episode.jsonl`, `final.json` and `recording.json` alongside it. StarDojo renders Stardew Valley's two-dimensional screens. The model-run review should check that each video decodes and has the expected start and action frames.

The public action path has positive end-to-end reference traces for selected tasks. Before interpreting failed tasks or picking the formal suite, check reachable interaction paths for the upstream task mechanics, especially specialized menus such as the mine elevator, animal purchase and construction screens. The `choose_option` dispatch handles dialogue, normal shops and chests. Suite version 1.2.0 also exposes `menu_click X Y` for the mine elevator, livestock purchase and carpenter menus. It forwards screenshot coordinates to the original menu handlers, including the old/current mouse position the carpenter uses for placement. Game rules, costs, construction duration, saves and grading continue to come from the frozen upstream tasks and game. Rebuild the private assets with the preparation script to install the revised mod. A startup and single-step check does not establish that every task has a solvable public trajectory.

Suite version 1.2.2 makes a relative move return immediately when a menu is open, matching the native absolute and single-step move behavior. The agent can close the menu and continue moving. The simulator collects SMAPI console output and the mod's internal log as `stardojo-game.log` and `stardojo-mod.log`. These files are available to evaluators through Harbor's simulator artifacts.

Suite version 1.2.3 restores the upstream 30-second native socket limit for moves and observations. The standard client allows 45 seconds for a request to cover the native reply and the subsequent snapshot. It uses the upstream pathfinder and adjacent-tile fallback. A stalled route stops at the actual position, and the command ends. An action blocked by a prolonged game transition leaves an environment error with the blocking state in the simulator log.

Suite version 1.2.4 lets a native location transition finish before cancelling a movement at a doorway or pausing for the next observation. A warp that remains pending at the end of the bounded wait is recorded as an environment error with its native fade state. The game performs the original location change.

Sources are pinned in [vendor/SOURCE.json](../../benchmarks/stardojo/vendor/SOURCE.json). See also the [framework](../../../docs/game_framework.md).
