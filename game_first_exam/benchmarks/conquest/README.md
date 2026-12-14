# Conquest • one frozen bot per entrant

This integration uses the [kefik Conquest engine](https://github.com/kefik/conquest-engine-gui/tree/46fa6e56855e921989620afb26b81fab61946f65). Two coding agents each have 1800 seconds to develop and practice in separate Harbor sessions. Each session freezes one JavaScript file. A separate offline verifier plays only those two submissions.

## Run from the repository root

Use the repository's Harbor 0.23.0 environment, Linux amd64 Docker with Compose and a containerd image store. Choose a new directory visible to Docker. Each profile supplies one native Harbor agent. Replace the two oracle profiles with your chosen configurations for a real contest.

    python scripts/conquest_pair.py /path/to/new-run configs/harbor/oracle.json configs/harbor/oracle.json
    python scripts/conquest_pair.py /path/to/new-smoke configs/harbor/oracle.json configs/harbor/oracle.json --smoke

The launcher runs the two sessions sequentially. No file from the first session is mounted in the second. The standard suite plays five seeds twice each. Smoke plays one seed twice. Both swap seats. An oracle mirror match tests the wiring. It does not measure model quality.

## Practice and submission

From /app use these commands during development.

    python kit/practice.py status
    cp output/bot.js /app/previous.js
    python kit/practice.py play --opponent builtin --seed 12345
    python kit/practice.py play --opponent self --seat 2
    python kit/practice.py play --opponent-file /app/previous.js
    python kit/practice.py validate

Practice shares the session clock. There is no practice quota. Use any integer seed from 0 to 2147483647. The default opponent is the single built-in bot in sim. Self-play uses a separate JS context for each seat. Practice never selects a submission. Harbor collects /app/output/bot.js at session end, including timeout. The unmodified starter and invalid files are not entered.

## Scores and evidence

Harbor's submission_present and bot_frozen indicate file collection only. Never interpret this as a competitive score. The official score is in match/report/report.json. Each player's win rate is wins divided by scheduled games. Most wins takes the match. Equal wins tie. Draws and double forfeits award neither side a win. If a file is missing, the report records missing_submission and there is no match or replay.

Each agent may also be run separately with scripts/efe.py run --game-suite conquest --standard and a native Harbor profile. This installs the session clock hook. Pair two distinct finished trial directories from the same task digest and budget. The output directory must be new.

    python scripts/conquest_match.py /path/to/match /path/to/trial-A /path/to/trial-B
    python scripts/conquest_match.py --verify /path/to/match

The host records the seat mapping and hashes in audit.json. The verifier mounts the two frozen entries read-only without networking. The report directory includes a schedule, per-game evidence, replay.html for all games and replay.mp4 for the opening game. Verification checks hashes, the schedule, terminal log summaries, verdicts and scores. It trusts the worker fault records. It does not authenticate the organizer or rerun the bots. Protocol 2.0 rejects earlier fixed-opponent trial digests. Prior logs remain usable for offline replay.

## Native rules and adaptations

- `native/conquest/` contains the Java source paths in `SOURCE.json` unchanged, covered by `native/LICENCE`. `native/Match.java` is our launcher. It uses `ConquestFightRound` and the upstream competition settings. Both sides observe the full native map. Base income is five, the cap is 100 rounds and the fight mode is `CONTINUAL_1_1_A60_D70`. The native 10 s response deadline remains in place.
- `adapter.py` owns one complete duel. The Game Exam instance envelope carries `game-standard/2.2` for registry validation. The exported task declares `conquest-bot/2.0` because an agent develops a whole program and cannot submit actions during official games. The event fingerprint hashes the JSON list of official seeds, entrant count and the files image digest without its prefix, using Python's default JSON spacing.
- `native/worker.cjs` loads only guest JavaScript into QuickJS 0.32.0. No host object or file path is passed into guest code. Date and Math.random are removed. The launcher limits source bytes to 256 KiB. The worker caps JS memory at 32 MiB, stack at 512 KiB, interrupt polls at 500 per call and 5000 per game, with a 500 ms interrupt deadline for a call. Poll counts are version-specific. Safety timeouts can depend on machine load. Use a fresh verifier per trial and a trusted Docker host. The WASM runtime and wrappers remain part of the trusted computing base.
- The worker enforces six distinct candidate IDs, one printable ASCII response up to 4096 characters per request, and no output for notifications. Orders use one or two digits for region IDs and at most six digits for army counts. The native engine checks ownership, adjacency and amounts. After a fault the worker drains requests with a deterministic opening and passes. A fault overrides the native outcome, two faults yield two losses. Missing worker records, process failure, incomplete replays or a 30 s game watchdog are infrastructure errors. Preserve the incomplete directory and investigate before rerunning.
- `game-NNNN.log.gz` retains the raw engine record. `game-NNNN.json` separately reports elimination, regions, armies, draw or forfeit, both original verdicts, seed, seat order, entry hashes and replay SHA256. An engine `NONE` can be a tournament win on regions or armies. `replay.mp4` shows each map update of the first duel as a region grid, independent of native GUI coordinates.
- The public regression seeds come from the upstream generator initialized with 426587. They are available in source control. No blind-test claim is made. A different seed list requires a separately versioned event.

## Regression

```sh
python ci_checks/check-games.py
docker build -f game_first_exam/tests/envs/conquest.Dockerfile -t game-tests:conquest .
docker run --rm --network none -v "$PWD:/repo:ro" game-tests:conquest bash game_first_exam/tests/run.sh conquest
python game_first_exam/tests/test_game_harbor.py
```

The dedicated test environment compiles Java in a temporary directory. The common suite runs separately in its own pinned environment. When changing runtime files, update the files image version, file hashes, task COPY pins, instance fingerprints and task DIGESTs together. Recheck both suites.
