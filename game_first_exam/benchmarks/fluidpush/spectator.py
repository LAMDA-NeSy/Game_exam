import numpy as np
from PIL import Image, ImageDraw, ImageFont
from metric_rules import TARGETS, CHECKS


def draw(s, family, steps, limit):
    im = Image.new("RGB", (800, 480), "#122336")
    pen = ImageDraw.Draw(im)
    _, distance, markers = TARGETS[family]
    pen.rectangle((24, 24, 456, 456), "#0e506c")
    for x, y in s["pixels"]:
        x, y = 24+x*1.68, 456-y*1.68
        pen.ellipse((x-2, y-2, x+2, y+2), "#9df69d")
    x, y = (24+s["goal"][0]*1.68, 456-s["goal"][1]*1.68)
    pen.ellipse((x-10, y-10, x+10, y+10), "#ffc15f", "#fff", width=2)
    if family in CHECKS:
        checkpoint = s.get("next_checkpoint")
        if not checkpoint:
            checkpoint = next(g for g in CHECKS[family] if g[0] >= steps)
        turn, distance, markers, left, right, bottom, top = checkpoint
        box = (24+left*1.68, 456-top*1.68, 24+right*1.68, 456-bottom*1.68)
        pen.rectangle(box, outline="#ffcf60", width=2)
        cx, cy = s["center"]
        x, y = 24+cx*1.68, 456-cy*1.68
        pen.ellipse((x-3, y-3, x+3, y+3), "#e8346c", "#fff")
        lines = ["PUSH BACK", family.upper(), f"Turn   {steps} / {limit}", f"Check at step {turn}",
                 f"Gap   {s['gap']} <= {distance}", f"Count   {s['count']} >= {markers}",
                 f"X   {cx}   [{left}, {right}]", f"Y   {cy}   [{bottom}, {top}]", s["status"]]
        for i, line in enumerate(lines):
            pen.text((486, 30+i*49), line, "#ffcf60" if i == 3 else "#9df69d" if i in (0, 8) else "#ffffff",
                     font=ImageFont.load_default(size=22))
    else:
        for i, t in enumerate(["PUSH BACK", family.upper(), f"Gap   {s['gap']} / {distance}",
                               f"Markers   {len(s['pixels'])} / {markers}", f"Turn   {steps} / {limit}", s["status"]]):
            pen.text((490, 48+i*68), t, "#9df69d" if i in (0, 5) else "#ffffff", font=ImageFont.load_default(size=24))
    return np.asarray(im)
