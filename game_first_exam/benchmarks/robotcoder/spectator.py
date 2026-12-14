import numpy as np
from PIL import Image, ImageDraw, ImageFont


def draw(s, family, steps, limit):
    im = Image.new("RGB", (800, 480), "#122336")
    pen = ImageDraw.Draw(im)
    s = dict(s, width=len(s["grid"][0]), height=len(s["grid"]))
    size = min(448 // s["width"], 448 // s["height"])

    def tile(x, y, color, symbol):
        x = 240 + (x - s["width"]/2 + .5)*size
        y = 240 + (y - s["height"]/2 + .5)*size
        r = size*.46
        pen.rounded_rectangle((x-r, y-r, x+r, y+r), size//6, color)
        pen.text((x, y), symbol, "#ffffff", font=ImageFont.load_default(size=size//2), anchor="mm")

    for y, row in enumerate(s["grid"]):
        for x, letter in enumerate(row):
            color = {"_": "#28455b", "F": "#516983", "G": "#159387"}.get(
                letter, "#b36b16" if letter.islower() else "#784ab2")
            tile(x, y, color, "" if letter in "_F" else letter)
    x, y, direction = s["robot"]
    tile(x, y, "#101c28", "^>v<"[direction])
    state = "PASS" if s["won"] else ("FAIL" if s["ran"] else "EDIT")
    code = s["program"]
    lines = ["Robot Coder", family.upper(), f"Actions  {steps} / {limit}", state]
    lines += [code[i:i+15] for i in range(0, len(code), 15)]
    for i, line in enumerate(lines):
        pen.text((490, 38+i*48), line, "#71e5ce" if i in (0, 3) else "#ffffff",
                 font=ImageFont.load_default(size=28 if not i else 22))
    return np.asarray(im)
