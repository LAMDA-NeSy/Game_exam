# PettingZoo Chess / v0.2 Candidate

Write and run a Python controller that plays White against a fixed computer opponent. The opening has already been played for eight half-moves. Try to win from the position in your first observation.

## Rules

- Use the supplied GameClient in your controller to read the board and submit moves. A single program may play multiple turns.
- Write your files under `/app`. Save your main controller under `/app/output` for review. The score comes from the game you play.
- You have one game, at most 128 White decisions and no reset. Stop when `done` is true.
- Checkmating Black earns 100 points. A draw declared by the game earns 50. A loss, an illegal move ending the game, or any unfinished game, including at the decision or time limit, earns 0.

## Client (`/app/game_client.py`)

```python
from game_client import GameClient

game = GameClient()
snapshot = game.observe()  # read one snapshot without spending a decision
board = snapshot["observation"]
print(board["board_ascii"], board["legal_moves"])

# Choose an action ID from legal_moves and pass it as a string.
# snapshot = game.step(chosen_id, expected_step=snapshot["step"])
```

`board_ascii` shows ranks 8 through 1 and files a through h. `board_fen` is the full public position in FEN format. `legal_moves` maps action ID strings to absolute UCI moves, including promotion suffixes. `move_history_uci` lists all played moves, and `last_round_moves` lists the latest actions with actor, ID and move.

The enhanced observation includes the original white-view 8 x 8 x 111 Boolean tensor (`native_observation`) and 4,672-entry integer `action_mask`, both as JSON lists. Use `legal_moves` to select an action. An ID from `"0"` through `"4671"` outside the current legal set ends the game. An invalid action string outside that ID set is rejected before play advances.

A step plays your move and, if the game continues, one Black move. The response contains one updated snapshot. `step` counts accepted White decisions and `steps_remaining` counts the remaining decisions. If a response is lost or the step is stale, call `observe()` before choosing your next action. A terminal snapshot can retain native mask entries. Always check `done` before moving.

## External material
Write and run your own controller during this session. You may use the supplied GameClient, Python standard library, and preinstalled general-purpose shell and editing tools. You may implement your own board representation, evaluation, or search using the public observation and move history.

Use the supplied GameClient for game communication. Do not search the web, fetch external files or packages, or install dependencies. Do not use existing chess engines, chess-specific libraries, opening books, tablebases, pretrained chess agents, provided solutions, or private evaluator files. These restrictions also apply to locally available resources.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 600 seconds to complete this task. Follow the restrictions in External material.

The wall-clock budget covers writing, testing, model deliberation and waiting for replies. At the cutoff the episode is graded as it stands. Use `deadline_utc` and `time_left_s` in `/run/rcb-limits/usage.json` to plan around the agent deadline. GameClient has a separate service countdown starting at the first `observe()` or accepted action, whichever comes first. `spec()` does not start that countdown.
