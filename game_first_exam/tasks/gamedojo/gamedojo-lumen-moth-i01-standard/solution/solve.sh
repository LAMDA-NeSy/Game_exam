#!/bin/bash
set -euo pipefail
python3 - <<'PYCODE'
from game_client import GameClient

client = GameClient()
obs = client.observe()
plan = ["move=right", "move=right; action=slash_101010", "action=slash_010101"]
i = 0
while not obs["done"] and i < 500:
    obs = client.step(plan[i % len(plan)], obs["step"])
    i += 1
# GameDojo has no guaranteed win for a fixed plan. Ending the reference program
# seals whatever boss damage it achieved.
print("Reference episode completed in", obs["step"], "steps")
PYCODE
