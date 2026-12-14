import numpy as np
from PIL import Image, ImageDraw, ImageFont


def draw(s, family, steps, limit):
    image = Image.new("RGB", (800, 480), "#12182b")
    p = ImageDraw.Draw(image)
    terrain = s["terrain"]
    w, h = len(terrain[0]), len(terrain)
    scale = min(550/w, 442/h)
    x0, y0 = (580-w*scale)/2, (480-h*scale)/2
    colors = {"1": "#c3deef", "2": "#394e6a", "3": "#71efa6"}
    p.rectangle((x0, y0, x0+w*scale, y0+h*scale), "#1e2943")
    for j, row in enumerate(terrain):
        for i, t in enumerate(row):
            x, y = x0+i*scale, y0+j*scale
            if t == "4":
                p.polygon([(x, y+scale), (x+scale, y+scale), (x+scale/2, y)], "#ff716e")
            elif t in colors:
                p.rectangle((x, y, x+scale, y+scale), colors[t])
    for key, color in (("A", "#379dff"), ("B", "#ffae48")):
        if s[key]:
            px, py, orientation = s[key]
            x, y = x0+px*scale/16, y0+py*scale/16
            rx, ry = (4, scale) if orientation in "LR" else (scale, 4)
            p.ellipse((x-rx, y-ry, x+rx, y+ry), color, "#fff")
    x, y = x0+s["x"]*scale/16, y0+s["y"]*scale/16
    p.line((x, y, x+s["vx"]*scale*.9, y+s["vy"]*scale*.9), "#fff489", 2)
    r = max(4, scale/2)
    p.ellipse((x-r, y-r, x+r, y+r), "#101119", "#fff489", 2)
    text = ["FLYKT", f"Level {s['level']}", family.upper(), f"Turn {steps} / {limit}",
            f"x  {s['x']}", f"y  {s['y']}", "Ground" if s["grounded"] else "Airborne", s["status"]]
    for i, line in enumerate(text):
        p.text((595, 38+i*54), line, "#71efa6" if i in (0, 7) else "#eee",
               font=ImageFont.load_default(size=20))
    return np.asarray(image)
