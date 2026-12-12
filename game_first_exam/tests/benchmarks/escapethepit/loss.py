"""Reach the first snake repeatedly and run into it until the budget runs out."""
from game_client import GameClient

game = GameClient()
state = game.observe()
while not state["done"]:
    action = "right" if state["observation"]["depth"] == 9 else "up"
    state = game.step(action, state["step"])
