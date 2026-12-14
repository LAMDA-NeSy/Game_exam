import numpy as np
from PIL import Image, ImageDraw, ImageFont

from metric_rules import TARGETS


def draw(s, family, steps, limit):
    im = Image.new("RGB", (800, 480), "#0e1b31")
    pen = ImageDraw.Draw(im)
    mint = "#67e4cb"
    amber = "#ffca62"
    snow = "#eff8ff"
    small = ImageFont.load_default(size=13)
    large = ImageFont.load_default(size=21)
    _, pads, gems, _, _, _, _ = TARGETS[family]
    x, y, z = s["position"]
    pen.text((20, 12), "WANDER   /   "+family.upper(), snow, font=large)
    pen.text((770, 12), f"{steps} / {limit}     {s['status']}", mint, font=large, anchor="ra")
    pen.rounded_rectangle((14, 50, 470, 466), 16, "#142742")
    pen.rounded_rectangle((486, 50, 786, 314), 16, "#142742")
    pen.text((30, 60), "MAP   /   NORTH UP", mint, font=small)
    pen.text((501, 60), "ELEVATION   /   EAST RIGHT", mint, font=small)
    for i, x1, y1, z1, x2, y2, z2 in sorted(s["islands"], key=lambda a: a[5]):
        color = "#407f86" if i in s["landings"] else "#355077"
        edge = amber if i in pads else "#6683a4"
        if abs((x1+x2)/2-x) < 2250 and abs((z1+z2)/2-z) < 2100:
            left, right = max(25, 242+(x1-x)*.1), min(458, 242+(x2-x)*.1)
            top, bottom = max(82, 270+(z1-z)*.1), min(450, 270+(z2-z)*.1)
            if right > left and bottom > top:
                pen.rectangle((left, top, right, bottom), color, edge)
                if right-left >= 13 and bottom-top >= 13:
                    pen.text(((left+right)/2, (top+bottom)/2), str(i), snow, font=small, anchor="mm")
        if z1-150 <= z <= z2+150:
            left, right = max(497, 636+(x1-x)*.1), min(775, 636+(x2-x)*.1)
            top, bottom = max(82, 196-(y2-y)*.1), min(303, 196-(y1-y)*.1)
            if right > left and bottom > top:
                pen.rectangle((left, top, right, bottom), color, edge)
    for i, (gx, _, gz) in enumerate(s["crystals"]):
        px, pz = 242+(gx-x)*.1, 270+(gz-z)*.1
        if 35 < px < 450 and 90 < pz < 440:
            color = mint if i in s["visited"] else amber if i in gems else snow
            pen.polygon([(px, pz-8), (px+5, pz), (px, pz+8), (px-5, pz)], color)
            pen.text((px+6, pz-15), f"C{i}", color, font=small)
    if s["anchor"]:
        dx, dy, dz = (u-v for u, v in zip(s["anchor"], s["position"]))
        for cx, cy, dx, dv, size in [(242, 270, dx, dz, 175), (636, 196, dx, -dy, 100)]:
            k = min(.1, size/max(1, abs(dx), abs(dv)))
            pen.line((cx, cy, cx+k*dx, cy+k*dv), amber, 3)
    for cx, cy in [(242, 270), (636, 196)]:
        pen.ellipse((cx-6, cy-6, cx+6, cy+6), "#fe7357", snow, 2)
    pen.text((500, 330), f"HOOK    {s['rope'].upper()}    {s['charge']:.0f}%", snow, font=large)
    pen.rectangle((500, 366, 770, 374), "#273c56")
    pen.rectangle((500, 366, 500+2.7*s["charge"], 374), mint)
    pen.text((500, 389), f"Crystals    {' / '.join(map(str, s['visited']))}", amber, font=small)
    pen.text((500, 415), f"Casts    {s['casts']}        Falls    {s['falls']}", snow, font=small)
    pen.text((500, 440), f"XYZ    {x:.0f}    {y:.0f}    {z:.0f}", snow, font=small)
    return np.asarray(im)
