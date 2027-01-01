#!/usr/bin/env python3
"""Create New Year GIFs using the original fireworks background."""

#zum erstellen des GIFs 
#python3 HappyNewYear2027.py Site2.gif --palette cool

import argparse
import math
import random
import shutil
import subprocess
import tempfile
from pathlib import Path


HERE = Path(__file__).resolve().parent
GIF = HERE / "HappyNewYear2027.gif"
BACKGROUND = HERE / "HappyNewYear2027_background.png"
WIDTH = HEIGHT = 640
FRAME_COUNT = 175
FPS = 12.5


def burst(x, y, age, color, seed):
    if age < 0 or age > 1:
        return ""

    rng = random.Random(seed)
    radius = 10 + age * 112
    opacity = max(0, (1 - age) ** 0.8)
    parts = [
        f'<circle cx="{x}" cy="{y}" r="{radius * 0.24:.1f}" '
        f'fill="{color}" opacity="{opacity * 0.62:.2f}"/>'
    ]
    for _ in range(54):
        angle = rng.random() * math.tau
        distance = radius * (0.48 + rng.random() * 0.64)
        px = x + math.cos(angle) * distance
        py = y + math.sin(angle) * distance
        size = 1.1 + rng.random() * 2.2
        parts.append(
            f'<line x1="{x}" y1="{y}" x2="{px:.1f}" y2="{py:.1f}" '
            f'stroke="{color}" stroke-width="1.5" '
            f'opacity="{opacity * 0.65:.2f}"/>'
        )
        parts.append(
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{size:.1f}" '
            f'fill="{rng.choice((color, "#ffffff", "#fff3bb"))}" '
            f'opacity="{opacity:.2f}"/>'
        )
    return "".join(parts)


def overlay(frame, cool_palette=False):
    seconds = frame / FPS
    fireworks = ""
    launches = (
        (220, 155, 0.0, "#ff3888", 17),
        (420, 175, 0.58, "#31e6ff", 31),
        (340, 125, 1.16, "#a879ff", 53),
        (205, 285, 1.74, "#63ff8b", 71),
        (430, 270, 2.32, "#ff9c32", 89),
        (325, 215, 2.9, "#ff54ed", 107),
        (210, 310, 3.48, "#ffe53b", 127),
        (430, 315, 4.06, "#32ffcf", 149),
        (370, 140, 4.64, "#ff5570", 163),
        (250, 185, 5.22, "#7d87ff", 181),
    )
    cool_colors = (
        "#47dfff",
        "#6484ff",
        "#c26bff",
        "#58c9ff",
        "#ff6bcf",
        "#8ea1ff",
        "#39f0dc",
        "#b17cff",
        "#ff80dd",
        "#60b9ff",
    )
    for index, (x, y, start, color, seed) in enumerate(launches):
        if cool_palette:
            color = cool_colors[index]
        age = (seconds - start) / 1.15
        fireworks += burst(x, y, age, color, seed)
        if -0.4 < age < 0.05:
            launch_y = y + 95 * max(0, 1 - (age + 0.5) / 0.55)
            fireworks += (
                f'<path d="M{x} {launch_y + 35:.1f} L{x} {launch_y:.1f}" '
                f'stroke="{color}" stroke-width="3" opacity=".9"/>'
                f'<circle cx="{x}" cy="{launch_y:.1f}" r="4" fill="#fff"/>'
            )

    twinkles = ""
    rng = random.Random(2027 + frame)
    if seconds < 6.1:
        for _ in range(28):
            x = rng.uniform(150, 490)
            y = rng.uniform(190, 455)
            colors = (
                cool_colors[:5]
                if cool_palette
                else ("#ff3888", "#31e6ff", "#a879ff", "#63ff8b", "#ffcf42")
            )
            color = rng.choice(colors)
            twinkles += (
                f'<circle cx="{x:.1f}" cy="{y:.1f}" '
                f'r="{rng.uniform(1, 2.6):.1f}" fill="{color}" '
                f'opacity="{rng.uniform(.25, .95):.2f}"/>'
            )

    title = ""
    if frame >= 75:
        rng = random.Random(9200 + frame)
        glitter = "".join(
            f'<circle cx="{rng.uniform(90, 550):.1f}" '
            f'cy="{rng.uniform(245, 365):.1f}" '
            f'r="{rng.uniform(.7, 2.5):.1f}" '
            f'fill="{rng.choice(("#fff1bc", "#ffbd4a", "#ffffff"))}" '
            f'opacity="{rng.uniform(.35, 1):.2f}"/>'
            for _ in range(180)
        )
        palette = (
            cool_colors[:5]
            if cool_palette
            else ("#ff3888", "#31e6ff", "#a879ff", "#63ff8b", "#ffcf42")
        )
        defs = """
        <defs>
          <linearGradient id="gold" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stop-color="#fff8d8"/>
            <stop offset=".48" stop-color="#ffdb79"/>
            <stop offset="1" stop-color="#f59c27"/>
          </linearGradient>
          <filter id="glow" x="-30%" y="-40%" width="160%" height="180%">
            <feGaussianBlur stdDeviation="8"/>
          </filter>
        </defs>
        """

        progress = min(1, (frame - 74) / 12)
        title = f"""
        {defs}
        <clipPath id="greeting">
          <text x="320" y="325" text-anchor="middle"
            font-family="DejaVu Serif" font-size="38" font-weight="bold">
            Happy New \n Year 2027!
          </text>
        </clipPath>
        <g opacity="{progress * .8:.2f}" filter="url(#glow)" fill="#ffc64f"
          text-anchor="middle" font-family="DejaVu Serif" font-size="38"
          font-weight="bold">
          <text x="320" y="325">Happy New \n Year 2027!</text>
        </g>
        <g clip-path="url(#greeting)" opacity="{progress:.2f}">
          <rect x="45" y="275" width="550" height="70" fill="url(#gold)"/>
          {glitter}
        </g>
        """

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" '
        f'height="{HEIGHT}">{fireworks}{twinkles}{title}</svg>'
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "output",
        nargs="?",
        default=str(GIF),
        help="output GIF path (default: HappyNewYear2027.gif)",
    )
    parser.add_argument(
        "--palette",
        choices=("festive", "cool"),
        default="festive",
        help="firework color palette",
    )
    args = parser.parse_args()
    output_path = Path(args.output).expanduser().resolve()
    cool_palette = args.palette == "cool"

    if shutil.which("convert") is None:
        raise SystemExit("ImageMagick is required (the `convert` command was not found).")
    if not BACKGROUND.is_file():
        raise SystemExit(f"Background image not found: {BACKGROUND}")

    with tempfile.TemporaryDirectory(prefix="new-year-fireworks-") as temp:
        directory = Path(temp)
        frames = []
        for index in range(FRAME_COUNT):
            svg = directory / f"overlay-{index:03d}.svg"
            result = directory / f"frame-{index:03d}.png"
            svg.write_text(overlay(index, cool_palette), encoding="utf-8")
            subprocess.run(
                [
                    "convert",
                    str(BACKGROUND),
                    "-background",
                    "none",
                    str(svg),
                    "-compose",
                    "over",
                    "-composite",
                    str(result),
                ],
                check=True,
            )
            frames.append(str(result))

        output = directory / "colorful.gif"
        subprocess.run(
            [
                "convert",
                "-delay",
                "8",
                *frames,
                "-loop",
                "0",
                "-layers",
                "Optimize",
                str(output),
            ],
            check=True,
        )
        shutil.copy2(output, output_path)

    print(f"Created {output_path} with the original fireworks background.")


if __name__ == "__main__":
    main()