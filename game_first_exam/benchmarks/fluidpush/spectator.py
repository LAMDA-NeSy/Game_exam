import numpy as np
from PIL import Image, ImageDraw, ImageFont
from metric_rules import TARGETS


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
    for i, t in enumerate(["PUSH BACK", family.upper(), f"Gap   {s['gap']} / {distance}",
                           f"Markers   {len(s['pixels'])} / {markers}", f"Turn   {steps} / {limit}", s["status"]]):
        pen.text((490, 48+i*68), t, "#9df69d" if i in (0, 5) else "#ffffff", font=ImageFont.load_default(size=24))
    return np.asarray(im)
