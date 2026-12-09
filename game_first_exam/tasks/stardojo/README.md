# StarDojo-Lite

The development suite `stardojo-lite` contains all 100 tasks from the five upstream Lite YAML files. The upstream difficulty labels are 56 easy, 27 medium and 17 hard. The suite uses the upstream 30, 50 and 200 action limits and a provisional 900-second wall clock. A formal scoring subset has yet to be chosen.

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

Sources are pinned in [vendor/SOURCE.json](../../benchmarks/stardojo/vendor/SOURCE.json). See also the [framework](../../../docs/game_framework.md).
