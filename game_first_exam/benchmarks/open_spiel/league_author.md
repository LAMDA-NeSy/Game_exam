# OpenSpiel controller authoring

Write `/app/output/controller.py` for **{track}**. You have **{seconds} seconds** to implement and test it. Save your final work as a single Python source file.

Implement `act(view)` and return one `id` string from `view["legal_actions"]`. Each entry contains an `id` and a human-readable `label`. The view also contains `game` (OpenSpiel ID), `parameters` (native settings), `seat` (0 or 1), `board` (the native text observation), and `history` (all prior native action IDs, including resolved dice rolls). These games have public prior moves and dice results. You can load OpenSpiel 2.0.2 with `pyspiel.load_game(view["game"], view["parameters"])`, create its initial state and apply `history` in order to reconstruct the position.

Use the three public practice examples to test both seats.

```sh
python /app/league_practice.py {track} /app/output/controller.py
```

Formal matches use separate positions or dice seeds and start a fresh controller process for each seat in every match. The controller can retain state across calls within a match. Your source is frozen after authoring. Each call has a {move_seconds}-second limit in a 1 CPU, 1 GiB offline container with the same Python game dependencies. Illegal moves, controller crashes and decision timeouts forfeit the match. Winners earn one point and draws earn half a point. The trusted game engine determines the result.

Use the installed libraries and local examples. Keep the controller self-contained. Do not use external sources or ready-made solutions for this task.
