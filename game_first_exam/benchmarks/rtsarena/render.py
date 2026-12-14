"""Verifier-only tactical map. Frames come from the original run."""

import json
from PIL import Image, ImageDraw
import imageio_ffmpeg as video


def render(folder, row):
    frames = json.loads((folder / "frames.json").read_text())
    if frames[0][0] != 0 or frames[-1][0] != row["ticks"]:
        raise ValueError("recording truncated")
    stream = video.write_frames(
        str(folder / "replay.mp4"),
        (512, 560),
        fps=6,
        output_params=["-threads", "1"],
        ffmpeg_log_level="error",
    )
    stream.send(None)
    try:
        for tick, points in frames:
            im = Image.new("RGB", (512, 560), "#101928")
            d = ImageDraw.Draw(im)
            for n in range(0, 97, 8):
                x = 16 + 5 * n
                d.line((x, 48, x, 528), "#24354b")
                d.line((16, x + 32, 496, x + 32), "#24354b")
            for owner, x, y, building in points:
                x, y = 18 + 5 * x, 50 + 5 * y
                color = "#47d8ff" if owner == 1 else "#ff856c"
                if building:
                    d.rectangle((x - 5, y - 5, x + 5, y + 5), outline=color, width=2)
                else:
                    d.ellipse((x - 2, y - 2, x + 2, y + 2), color)
            d.text(
                (16, 15),
                f"RTS ARENA    {tick / 10:.1f} s     Seed {row['seed']}    A = P{row['seat']}",
                fill="white",
                font_size=15,
            )
            d.text(
                (16, 535),
                "P1  Cyan     P2  Coral     Squares = buildings     Dots = units",
                fill="white",
                font_size=13,
            )
            stream.send(im.tobytes())
    finally:
        stream.close()
