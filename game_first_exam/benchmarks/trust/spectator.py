"""Audit view of native moves, flips and match-level targets."""
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont

INK, MUTED = "#f1f7fa", "#b0becd"
C, D, AMBER = "#68dfbd", "#ff978d", "#f9c768"


@lru_cache(maxsize=8)
def font(size):
    return ImageFont.load_default(size=size)


def draw(s):
    image = Image.new("RGB", (960, 608), "#101f30")
    d = ImageDraw.Draw(image)

    def label(x, y, text, color=INK, size=16):
        d.text((x, y), str(text), fill=color, font=font(size))

    label(24, 16, "The Evolution of Trust", size=27)
    label(335, 22, s["family"].upper(), AMBER, 19)
    label(533, 23, f"Rounds   {s['completed_rounds']} / {s['rounds']}")
    label(719, 23, f"Choices   {s['tick']}")
    label(860, 22, s["status"], {"WIN": C, "LOSS": D, "PLAY": INK}[s["status"]], 19)

    if s["memory"]:
        key = s["next_key"] or "complete"
        label(24, 64, f"Shared policy    /    {s['memory']}-round memory    /    next decision   {key}", MUTED)
    else:
        label(24, 64, "Direct play    /    choose once per round", MUTED)
    label(26, 103, "OPPONENT", MUTED, 14)
    label(180, 103, "ACTUAL MOVES    /    TOP ROW IS YOURS", MUTED, 14)
    label(703, 103, "YOUR SCORE", MUTED, 14)
    label(845, 103, "MUTUAL C", MUTED, 14)
    for row, match in enumerate(s["matches"]):
        y = 130 + row * 57
        d.rounded_rectangle((18, y, 942, y + 51), 8, fill="#203248")
        label(28, y + 15, f"{row+1}    {match['opponent']}", size=17)
        for turn in range(s["rounds"]):
            pair = match["history"][turn] if turn < s["completed_rounds"] else "  "
            for player, side in enumerate(("flip_you", "flip_rival")):
                x, top = 180 + turn * 20, y + 6 + player * 21
                fill = {"C": C, "D": D, " ": "#354961"}[pair[player]]
                d.rounded_rectangle((x, top, x + 17, top + 17), 3, fill=fill,
                                    outline=AMBER if turn + 1 in match[side] else None, width=2)
                label(x + 4, top + 1, pair[player], "#112536", 13)
        for x, field in [(705, "score"), (846, "mutual")]:
            target = match["min_" + field]
            value = match[field]
            label(x, y + 14, f"{value} / {target}", C if value >= target else INK, 19)

    label(24, 544, "C    Cooperate", C)
    label(177, 544, "D    Cheat", D)
    label(307, 544, "Gold border    Scheduled mistake", AMBER)
    label(655, 544, "Values    Actual / minimum", MUTED)
    label(24, 573, "All matches must meet both targets." if s["family"] != "repair"
          else "Round 7 must be CD. Recover with CC in rounds 8 and 9.", MUTED)
    return np.asarray(image)
