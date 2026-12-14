import numpy as np
from PIL import Image, ImageDraw, ImageFont


def draw(s, family, steps, limit):
    im = Image.new("RGB", (800, 480), "#122336")
    pen = ImageDraw.Draw(im)

    def label(x, y, text, color="#eaf4f8", size=22):
        pen.text((x, y), text, color, font=ImageFont.load_default(size=size))

    label(26, 22, "BACKORDER   /   "+family.upper(), "#6fe0cc")
    label(30, 78, f"RACK {s['rack']}    |    Hand   {s['held'] or 'empty'}")
    for j, key in enumerate(s["parcels"]):
        x, y = 30+210*(j % 2), 126+84*(2-j//2)
        pen.rounded_rectangle((x, y, x+194, y+72), 8, "#dfae6c" if key else "#466072")
        label(x+12, y+22, f"{j}    {key or '—'}", "#13263c")
    if "manifest" in s:
        rows = {row[0]: row for row in s["manifest"]}
        label(474, 78, "DISPATCH OPTIONS")
        for j, order in enumerate(s["orders"]):
            _, rack, slot, first, last = rows[order]
            label(474, 128+j*47, f"{order}  R{rack}/{slot}   [{first}, {last}]", "#6fe0cc", 18)
        color = "#ff9770" if s["violation"] else "#6fe0cc"
        label(30, 370, f"Rack changes   {s['switches']} / {s['switch_limit']}    {s['violation'] or ''}", color, 18)
    else:
        label(500, 78, "NEXT ORDERS")
        for j, order in enumerate(s["orders"]):
            label(500, 128+j*47, f"{s['done']+1+j:02}    {order}", "#6fe0cc" if not j else "#eaf4f8")
    label(500, 336, f"Score  {s['score']}    {s['seconds']} s")
    label(30, 411, f"Delivered   {s['done']} / {s['total']}       Actions   {steps} / {limit}       {s['status']}")
    return np.asarray(im)
