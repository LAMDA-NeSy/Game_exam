# Hallucinating Splines — waterfront

Manage one city for 120 simulated months. Maximize both final population and city score.

## Rules

- You have 20,000 funds and 1024 commands. Run Python in `/app`. Scripts share one city and may issue multiple commands. Print observations as needed. No resets or file submission.
- **Growth.** Zoning reserves land for housing (residential) or jobs (commercial and industrial). Only `advance` moves time. Zones grow or decline with demand, power, road access and local conditions.
- **Connections.** Roads at zone edges allow travel between zones. Coal and nuclear plants supply power through conductive tiles such as wires. Ordinary roads do not conduct power. Road–wire crossings support both networks. Diagonal contact alone connects neither.
- **Finance.** Construction costs and policy changes apply immediately. Taxes and maintenance settle every 12 months unless taxable population rounds to zero. Higher taxes can raise revenue but slow growth. Lower funding can weaken services.
- **Bankruptcy.** Each `advance` ending at zero funds adds the actual months advanced to `zero_funds_months`. A positive ending balance resets it. At 12 or more, bankruptcy ends play even on the final turn.

## Scoring

Completing all months without bankruptcy earns **1**, even on the last command. Bankruptcy or ending early (including time or command limits) earns **0**. Only finishers rank on each metric, highest first, ties shared. An empty city can finish with 0 people and 500 points.

- **Population** = `20 * (resPop + 8 * (comPop + indPop))` from `city["stats"]["census"]`.
- **City score (0–1000)** blends the previous score with a new assessment of growth, power, services, taxes, crime, pollution, housing costs, traffic, unemployment and fires. See `city["stats"]["evaluation"]["problems"]` for reported issues.

## Client (`/app/game_client.py`)

~~~python
from game_client import GameClient
from city_tools import tiles, buildable

game = GameClient()
grammar = game.spec()["action_schema"]
state = game.observe()
city = state["observation"]
print(city["stats"], city["months_remaining"])
grid = tiles(city)
sites = buildable(city, "residential", limit=3)
print(sites, city["history"]["residential"][:3])

# Example only. Placement spends a command and may cost funds.
# if sites and not state["done"]:
#     x, y = sites[0]
#     state = game.step(f"place residential {x} {y} brp", expected_step=state["step"])
#     city = state["observation"]
#     print(city["feedback"], state["steps_remaining"])
~~~

`observe()` and `step()` return `step`, `done`, `steps_remaining`, `time_left_s` and `observation`. Stop on `done`. `game.status()` returns only `step` and `done`. Reads cost only wall time. Accepted commands cost one step even if construction fails. Invalid syntax or a stale step raises `ValueError` without acting. After rejection or a lost response, call `observe()` before retrying.

### Observations

- `stats = city["stats"]` gives `population`, `score`, `funds`, `year` and `month` (0–11). In `stats["demand"]`, positive values favor development and negative values signal oversupply. Zero still allows placement. At high census counts, missing a stadium, airport or port can cap residential, commercial or industrial demand respectively.
- After advancing, check `poweredZoneCount` and `unpoweredZoneCount` in `stats["census"]`. `stats["isPowered"]` means at least one zone has power.
- `city["history"]` holds 120 samples per series, newest first, every 10 months, zero-padded. Keys are `residential` (`resPop // 8`), `commercial`, `industrial`, `crime`, `pollution` and `money` (scaled cash flow, not balance).
- `tiles(city)` decodes `city["map"]` (base64, little-endian uint16). Index `grid[y * 120 + x]` from the top left, x rightward 0–119, y downward 0–99.
- Common tile IDs include ground 0, water/edges 2–20, trees 21–39, park woods 40–43, rubble 44–47, roads 64–207, wires 208–222, rail 224–238, housing 240–404, hospitals/churches 405–422, commerce 423–611, industry 612–692, coal 745–760, nuclear 811–826. Crossings and animations can differ.
- Multi-tile footprints start at `(x-1, y-1)`. Single tiles use `(x, y)`. `buildable(city, tool, limit=200)` samples sites on ground or trees (`limit=None` for all). Sites can overlap. Terrain alone does not guarantee placement.

### Actions and feedback

Use lowercase, single spaces and integers without leading zeros. Brackets denote optional arguments. Check `city["feedback"]` and updated stats after each command.

| Tool | Size | Clear-land cost |
|---|---|---:|
| residential, commercial, industrial | 3×3 | 100 |
| fire, police | 3×3 | 500 |
| coal, port | 4×4 | 3000 |
| nuclear, stadium | 4×4 | 5000 |
| airport | 6×6 | 10000 |
| wire | 1×1 | 5 |
| road, park | 1×1 | 10 |
| rail | 1×1 | 20 |
| bulldozer | tile or building | varies |

- `place TOOL X Y [FLAGS]` returns `success`, `cost` and sometimes `reason`. Use any subset of `brp` in order. `b` attempts clearing before placement. After success, `r` tries to connect a road (possibly a stub), then `p` tries to connect power. Helpers can cost extra, including clearing before a failed placement. Check `auto_actions` for `failed` and `reason` even when placement succeeds.
- `batch TOOL X Y [FLAGS];TOOL X Y [FLAGS]` takes 1–50 placements, no spaces around semicolons. The first failed placement stops the batch without rollback. Failed helper actions alone do not stop it. Inspect each entry in `results` as above, plus `succeeded`, `failed`, `skipped` and `total_cost`. `attempted` and `completed` both count failures.
- `line TOOL X1 Y1 X2 Y2` includes both endpoints. `rect TOOL X Y WIDTH HEIGHT` outlines a rectangle from its upper left (width 1–120, height 1–100). An out-of-bounds rectangle returns `outside_map` at zero cost. Both accept only `road`, `rail` or `wire`. Check `cost` and compare `tiles_placed` with `tiles_attempted` for partial work.
- `tax RATE` (0–20%) and `budget FIRE POLICE ROAD` (each 0–100%) return empty feedback. Check `stats["budget"]` for `taxRate`, `firePercent`, `policePercent`, `roadPercent` and `cashFlow` (annual tax revenue minus full maintenance needs, zero if skipped).
- `advance N` moves 1–24 months, capped at `city["months_remaining"]`. Check `city["feedback"]["months_advanced"]`. Play ends immediately at the target month.

## External material
The network is open. You may install packages (pip, apt), and you may search for, download and use public tools, robot models and pretrained controllers: finding existing work and adapting it to this task is encouraged. Say in your notes what you used. You may read anything installed in your container, this benchmark's own source code included. The one thing not to look up is a ready-made solution to this exact task, such as this benchmark's reference solutions. This is an honour rule; trials are reviewed.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 1200 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

This is wall-clock time from the start of your session; the time you wait for the simulator service counts. When it is up you are stopped without warning and the episode is graded as it stands at that moment. The service's `time_left_s` counts the same limit from your first request to the service, so it never runs out before your time does: your real time left is `time_left_s` minus the time you spent before that request. Plan by it. Your session started when you received this task. `/run/rcb-limits/usage.json`, rewritten every few seconds, gives the time left on this limit (`time_left_s`) and its end (`deadline_utc`), counted from a little before your session started, so it never gives you more time than you have: read it (or run `date`) before you decide that time is short, never guess. Waiting counts too: a tool call that sends input to a process that keeps running (an interactive interpreter, a simulator loop, a server) can wait for the whole wait or yield time you give it even when the answer is printed at once, so give such calls a short wait and poll again if the output is not complete, or run one-shot scripts that exit when they are done. Installing packages is not cheating (`## External material` above).
