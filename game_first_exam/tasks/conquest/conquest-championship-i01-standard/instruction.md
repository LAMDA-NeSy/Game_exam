# Conquest · Championship

You control one side in a two-player, full-map territory game. Your bot chooses starting regions, places reinforcements and issues orders each round.

**Task.** Write one JavaScript program in `/app/output/bot.js` that wins as many official games as possible. You may edit and practice until your session ends. The same final bytes play every match. There is no submit command. The file is collected when you finish or time expires.

## Rules
- **Develop and practice.** Use the built-in practice bot, play against the current file itself or choose a different version of your own. Practice as often as you like during the session. Choose any integer seed from 0 to 2147483647. It earns no points.
- **Submit one file.** Save a nonempty regular UTF-8 file up to 256 KiB with no NUL bytes. Missing files, links, oversized files and the untouched starter receive zero. No earlier practice version is restored.
- **Play autonomously.** A fresh QuickJS context runs each seat in each game. Memory persists within a game. No imports, clocks, host I/O or Math.random. Use deterministic logic. Each side has 32 MiB of JS memory, a 512 KiB stack, 500 interrupt polls per call, 5000 per game and a 500 ms safety timeout per call. The engine waits up to 10 s for a command.
- **Use the public protocol.** During a game your bot receives only its own protocol stream. Use the supplied kit and practice service. Do not seek hidden opponent code, private engine state, official inputs or verifier files. Official games cannot be reset or steered.
- **Inspect results yourself.** By default each practice game overwrites `/app/practice.json` with your seat’s `transcript` and a `game` summary. Check `winner`, `reason`, `rounds` and `faults` under `game`. Use `--out` to save separate results. They do not appear in your context automatically.

## Scoring
Your opponent is another agent's independently frozen bot. The official match uses five seeds for ten games, swapping seats on every seed. Only these two bots compete. Your win rate is your wins divided by all scheduled games. More wins takes the match, equal wins tie. Draws earn no wins. Script errors, budget overruns and malformed responses forfeit the game. If both bots forfeit, both lose that game. The practice bot never competes. Harbor records whether a file was frozen. A match needs two valid submissions.

## Client (`/app/kit/practice.py`)
```bash
cd /app
python kit/practice.py status
cp output/bot.js /app/v1.js
# Edit output/bot.js before submitting
python kit/practice.py validate
python kit/practice.py play --opponent self --seat 2 --seed 202
python kit/practice.py play --opponent-file /app/v1.js --out /app/comparison.json
python kit/practice.py play --opponent builtin --bot output/bot.js
```
Validation plays a full practice game and exits nonzero on a fault by your bot. The defaults are the built-in opponent, seat 1, seed 101 and `/app/output/bot.js`. Choose `--opponent self` for self-play or `--opponent-file PATH` for another strategy in a separate context. Use `status` to check `time_left_s`.

### Observations and controls
Define a synchronous global `function onLine(line)`. It receives one string at a time. Return `undefined` for notifications and a single string for `pick_starting_regions` and each `go`. Split incoming lines on whitespace. Use the exact lowercase commands below. Your seat is assigned each game.

**Setup.** `settings your_bot PLR1` and `settings opponent_bot PLR2` identify the two sides. The roles may reverse. Three `setup_map` notifications describe the board. Parse `super_regions` as continent ID and bonus pairs, `regions` as region ID and continent ID pairs, and `neighbors` as region ID and comma-separated neighbor list pairs. Add both directions for each edge.

**Opening.** `pick_starting_regions 10000 ...` offers two regions per continent, twelve in all. Return six different offered IDs separated by spaces in preference order. Each side receives three regions. The engine breaks conflicting choices randomly. Read the first map for the actual allocation.

**Round notifications.**
- `settings starting_armies N` gives this round's placement budget. Base income is five plus bonuses for fully held continents.
- `update_map` gives all 42 regions as repeated ID, owner and army count triples. Owners are `PLR1`, `PLR2` or `neutral`.
- `opponent_moves` can be empty. It lists observed orders from the previous round separated by spaces. The list can be incomplete even with full map visibility. A placement has four fields and an attack or transfer has five. Use the map for current ownership and counts.

**Round requests.** Both commands include the engine timeout in milliseconds. Return `No moves` or comma-separated orders for the requested phase, repeating your own seat ID on every order. Use single spaces within orders, one or two decimal digits per region ID and one to six per army count. Keep the entire response within 4096 printable ASCII characters. The native parser considers at most the first 51 orders.
- `go place_armies 10000` accepts orders such as `PLR1 place_armies 4 5`. Place positive amounts on your own regions within budget. Both sides deploy before movement. Track your own placements locally because there is no intervening map update.
- `go attack/transfer 10000` accepts orders such as `PLR1 attack/transfer 4 2 3`. Send a positive number from an owned region to a neighbor, leaving at least one behind. Use each directed edge at most once per round. Newly placed armies can move. Incoming transfers cannot move again that round.
- The engine preserves each side's order and interleaves both lists with randomized initiative. A friendly destination receives a transfer. Otherwise combat repeats until one side runs out. Each exchange independently gives the attacker a 60% chance to kill one defender and the defender a 70% chance to kill one attacker. If both sides run out simultaneously, one defender survives.
- A well-formed order may be reduced or ignored by the engine if it is illegal or the board has changed. Malformed replies forfeit the game. Eliminate the opponent or lead after 100 rounds by region count, then total armies. Equal totals draw.

## External material
You may install packages you need (pip, apt), and you may read anything installed in your container, the simulator's and this benchmark's own source code included. Please solve the task yourself: do not search the web for, or download, a ready-made solution to it, such as published or reference solutions, recorded demonstrations, or policies trained for it. This is an honour rule; trials are reviewed. The network reaches your model's API and the package registries (PyPI, Debian / Ubuntu archives) only.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 1800 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

The session clock includes planning, tool use and practice. Check time_left_s with the status command. Save your bot early. Only /app/output/bot.js at session end is graded, even on timeout. Formal matches run after collection and use a separate clock.
