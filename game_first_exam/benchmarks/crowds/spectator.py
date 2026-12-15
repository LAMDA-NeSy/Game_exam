"""One row per scenario or one tile per meeting, with a persistent selection bar."""
import numpy as np
from PIL import Image, ImageDraw

INK, DIM, GOLD = "#edf5fa", "#9eb3c5", "#ffcb68"
BASE, EMPTY, GREEN, RED = "#142333", "#32485d", "#68ddb4", "#fc876e"


def draw(s):
    image = Image.new("RGB", (880, 560), BASE)
    d = ImageDraw.Draw(image)
    mode = s["mode"]
    title = {"reach": "Add links", "cut": "Remove links", "seed": "Activate people",
             "accord": "Spread and protect", "panel": "Choose representatives"}[mode]
    d.text((24, 16), f"CROWDS    /    {title.upper()}    /    Decision {s['tick']}", fill=INK)
    d.text((24, 42), f"Selected options    {len(s['chosen'])} / {s['budget']}", fill=GOLD)
    spacing = min(11, 830 // len(s["options"]))
    for i in range(len(s["options"])):
        x = 25 + i * spacing
        d.rectangle((x, 65, x + max(1, spacing - 2), 78), fill=GOLD if i in s["chosen"] else EMPTY)
    shown = s["chosen"][-24:]
    prefix = "Highest 24 indices    " if len(s["chosen"]) > 24 else ""
    d.text((24, 88), prefix + ", ".join(map(str, shown)) if shown else "No options selected", fill=DIM)
    if mode == "panel":
        meetings(d, s)
    else:
        cascades(d, s)
    count = sum(r["passed"] for r in s["results"])
    total = len(s.get("cases") or s["meetings"])
    result = f"{count} / {total} passed     {s['coverage']:.1%} coverage" if s["submitted"] else "Plan not submitted"
    d.text((24, 521), f"{s['status']}    /    {result}", fill=INK)
    return np.asarray(image)


def cascades(d, s):
    d.text((24, 120), "Case      Each cell is a person.   Gold = active    Green border = required    Red border = protected", fill=DIM)
    for i, case in enumerate(s["cases"]):
        y = 150 + 25 * i
        result = s["results"][i] if s["submitted"] else None
        active = result["active"] if result else case["active"]
        d.text((24, y), f"{i + 1:02d}", fill=INK)
        spacing = min(15, 735 // s["people"])
        for j in range(s["people"]):
            x = 75 + spacing * j
            border = GREEN if j in case["required"] else RED if j in case["protected"] else EMPTY
            d.rectangle((x, y, x + spacing - 2, y + 15), fill=GOLD if j in active else EMPTY, outline=border, width=2 if spacing >= 8 else 1)
        if result:
            ok = result["passed"]
            d.text((817, y), "PASS" if ok else "MISS", fill=GREEN if ok else RED)


def meetings(d, s):
    d.text((24, 120), "Each tile is one meeting.   Green = every motion passed    Red = at least one motion failed", fill=DIM)
    for i, motions in enumerate(s["meetings"]):
        x, y = 24 + i % 8 * 104, 151 + i // 8 * 50
        color = EMPTY
        text = f"#{i + 1}"
        if s["submitted"]:
            r = s["results"][i]
            color = GREEN if r["passed"] else RED
            text += f"    {sum(n in (2, 3) for n in r['votes'])}/{len(motions)}"
        d.rounded_rectangle((x, y, x + 96, y + 41), radius=4, outline=color, width=2)
        d.text((x + 8, y + 13), text, fill=INK)
