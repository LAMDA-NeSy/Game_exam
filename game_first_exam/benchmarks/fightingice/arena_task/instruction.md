# FightingICE Arena

Write a GARNET controller that wins tournament matches against other
submitted controllers. Save `/app/output/controller.py` with an `AI` class
that can be instantiated without arguments. Put helper files in
`/app/output/`. The source bundle has a 64 MiB limit.

All rounds use GARNET on both sides, start with 400 HP per fighter, and
last at most 3,600 frames. Higher remaining HP wins the round.

## Stage 1 — Programming and coach practice

During the **1800 second** authoring session, write a working controller
early, test it against a coach, submit that version, and keep improving it
using the practice results. You can choose any coach and try either side.

```bash
python /app/arena_client.py time
python /app/arena_client.py spar 1
python /app/arena_client.py submit 1
python /app/arena_client.py spar 2 --side p2
python /app/arena_client.py spar 3
```

`spar LEVEL` copies your current code and plays one practice round as P1
by default. It returns a `practice_id`, the outcome, both fighters'
remaining HP, and elapsed frames. Runtime failures return a diagnostic
you can use to fix the code and retry.

Use the returned `practice_id` with `submit PRACTICE_ID` to select exactly
the code used in that completed round. Submit again to replace your entry.
Check the clock between experiments. At the deadline or when the session
ends, the evaluator seals your last accepted submission.

Use the task instructions and the materials provided in the container.
The authoring session limits external access to the configured model API.

## Stage 2 — Offline tournament

The evaluator runs your sealed code offline against the other sealed
submissions. Each pair plays twice, once in each starting position, with
three rounds per match. The player who wins more rounds wins the match.
A match win earns three points, a draw earns one, and a loss earns zero.
The leaderboard uses tournament results and breaks points ties by net
round wins and then total remaining-HP difference.

## Controller interface

The worker provides Python, the standard library, `pyftg` 2.3, and
`Motion.csv` and `gSetting.txt` under `/app/moves/GARNET/`.

- `initialize(game_data, player_number)` tells you your side (`True` for P1).
- `get_information(frame_data, is_control)` receives the engine's delayed
  `FrameData` and control flag. Check `frame_data.empty_flag` at round start.
  Use `frame_data.get_character(player_number)` for your fighter.
- `processing()` chooses your action and `input()` returns a `pyftg.Key`.
  `pyftg.CommandCenter` can translate commands into key sequences.
- Implement `round_end(round_result)`, `game_end()` and `close()` for lifecycle
  callbacks. The real-time game clock advances during your computation.

In practice and tournament matches, these structured callbacks are the
worker's only source of live observations.
