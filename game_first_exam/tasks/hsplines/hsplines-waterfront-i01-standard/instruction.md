# Hallucinating Splines — waterfront

Manage one city for 120 simulated months. Finish with the largest population and highest city score you can.

## Rules

- You start with 20000 funds, 1024 commands and no resets. Write and run Python in /app. A program can issue multiple commands. Running another program continues the same city. Your program receives the observations. Print or inspect the fields you need. No file submission is required.
- Only advance moves the calendar. Construction and finance take effect without advancing time. Zones can develop as time passes. Consider electricity, transport access, demand and maintenance.
- Each advance ending with zero funds adds the actual months advanced to zero_funds_months. A positive balance at the end of an advance resets this counter. At 12 or more the city goes bankrupt, even on the final turn.

## Scoring

- Finish all simulated months without bankruptcy to earn a completion reward of 1 and qualify for both rankings. There is no population threshold. Bankruptcy or ending early for any reason gives 0 completion reward. This includes running out of commands or wall time before reaching the horizon.
- Completed cities are ranked separately by final population and final city score, highest first. Ties share a rank. Read these values from city["stats"]["population"] and city["stats"]["score"]. City score ranges from 0 to 1000. Advancing through the full horizon without building gives 0 people and 500 points.

## Client (`/app/game_client.py`)

~~~python
from game_client import GameClient
from city_tools import tiles, buildable

game = GameClient()
state = game.observe()  # Current city and step number
city = state["observation"]
print(city["stats"], city["months_remaining"])
print(city["history"]["residential"][:3])  # Three most recent slots, newest first
grid = tiles(city)  # Row-major tuple of tile IDs
print(buildable(city, "park", limit=3))  # Sample (x, y) anchors

# Example of one command. Replace it with your chosen action.
if not state["done"]:
    state = game.step("tax 7", expected_step=state["step"])
    city = state["observation"]  # Refresh after every command
    print(city["stats"]["budget"], state["steps_remaining"])
~~~

Both observe() and step() return step, done, steps_remaining, time_left_s and observation. Stop when done is true. Each accepted command costs one step, even if construction fails. A malformed command or stale step raises ValueError without executing the command. After a rejection or an uncertain response, call observe() to check the step and current city before acting again. Read-only calls consume wall time but no steps. game.status() returns only step and done. game.spec() includes the exact command grammar.

### Observations

- city["stats"] includes population, score, funds, year, month (0–11), demand (residential, commercial and industrial), census, evaluation and budget. For citywide power coverage, read poweredZoneCount and unpoweredZoneCount from city["stats"]["census"].
- city also includes months_remaining, zero_funds_months, history, feedback, width, height and map. The map is a base64 string of little-endian unsigned 16-bit tile IDs. Use tiles(city)[y * 120 + x]. The top left is (0, 0), x increases right to 119 and y increases down to 99.
- city["history"] is a dictionary. Each of residential, commercial, industrial, crime, pollution and money holds 120 census samples, newest first, with unused slots set to zero. The engine adds one sample every 10 simulated months. Use stats for current population, funds and score.
- Common tile IDs include clear ground 0, water and edges 2–20, trees 21–39, park woods 40–43, rubble 44–47, roads 64–207, power lines 208–222, rail 224–238, housing 240–404, hospitals and churches 405–422, commerce 423–611 and industry 612–692. Crossings and animations can have distinct IDs.
- For buildings, (x, y) is one tile right and one tile down from the footprint's upper left. For single tiles it is the tile itself. buildable(city, tool, limit=200) samples in-bounds anchors whose entire footprint contains ground or trees. Pass limit=None for all such anchors. This terrain check does not guarantee success or account for funds.

### Actions and feedback

Use lowercase words, single spaces and decimal integers without leading zeros. Brackets mark optional arguments. Read the latest city["feedback"] and stats after each command.

| Tool | Footprint | Base cost on clear land |
|---|---|---:|
| residential, commercial, industrial | 3×3 | 100 |
| fire, police | 3×3 | 500 |
| coal, port | 4×4 | 3000 |
| nuclear, stadium | 4×4 | 5000 |
| airport | 6×6 | 10000 |
| wire | 1×1 | 5 |
| road, park | 1×1 | 10 |
| rail | 1×1 | 20 |
| bulldozer | target tile or building | varies |

- place TOOL X Y [FLAGS] returns success, cost and sometimes reason. Optionally append any combination of b (auto-bulldoze), r (auto-road) and p (auto-power) once each in that order, as one word such as brp. Clearing can cost money even when placement fails. Automatic work can add costs and is reported in auto_actions.
- batch TOOL X Y [FLAGS];TOOL X Y [FLAGS] accepts 1–50 placements separated by semicolons without surrounding spaces. Omit the word place in each item. The batch stops at the first failure and retains changes. Check results, succeeded, failed, skipped and total_cost. Both attempted and completed count attempts, including a failed one.
- line TOOL X1 Y1 X2 Y2 draws a line including both endpoints. rect TOOL X Y WIDTH HEIGHT draws an outline from its upper left. Width is 1–120 and height is 1–100. A rectangle extending outside the map fails with reason outside_map and zero cost. Both commands accept only road, rail or wire. They can succeed partially. For in-bounds commands, compare tiles_placed with tiles_attempted and check cost.
- tax RATE sets a rate of 0–20. budget FIRE POLICE ROAD sets percentages of 0–100 in that order. Both return empty feedback. Check stats["budget"] for taxRate, firePercent, policePercent and roadPercent.
- advance N moves 1–24 months, capped at the remaining months. Check feedback["months_advanced"]. Twelve months equal a year. Reaching the horizon ends play immediately.

## External material
The network is open. You may install packages (pip, apt), and you may search for, download and use public tools, robot models and pretrained controllers: finding existing work and adapting it to this task is encouraged. Say in your notes what you used. You may read anything installed in your container, this benchmark's own source code included. The one thing not to look up is a ready-made solution to this exact task, such as this benchmark's reference solutions. This is an honour rule; trials are reviewed.

## Resources
Your container: **1 CPUs**, **1 GiB of memory**, **256 processes and threads** and **2 GiB** of disk (new files under `/app`, `/tmp` and `/root`). Your container has no GPU. The simulator runs in its own container and does not count against these. CPU only slows you down; a process that goes over any other cap can be killed. Usage and caps: `/run/rcb-limits/usage.json`.

## Time limit
You have 1200 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.

This is wall-clock time from the start of your session; the time you wait for the simulator service counts. When it is up you are stopped without warning and the episode is graded as it stands at that moment. The service's `time_left_s` counts the same limit from your first request to the service, so it never runs out before your time does: your real time left is `time_left_s` minus the time you spent before that request. Plan by it. Your session started when you received this task. `/run/rcb-limits/usage.json`, rewritten every few seconds, gives the time left on this limit (`time_left_s`) and its end (`deadline_utc`), counted from a little before your session started, so it never gives you more time than you have: read it (or run `date`) before you decide that time is short, never guess. Waiting counts too: a tool call that sends input to a process that keeps running (an interactive interpreter, a simulator loop, a server) can wait for the whole wait or yield time you give it even when the answer is printed at once, so give such calls a short wait and poll again if the output is not complete, or run one-shot scripts that exit when they are done. Installing packages is not cheating (`## External material` above).
