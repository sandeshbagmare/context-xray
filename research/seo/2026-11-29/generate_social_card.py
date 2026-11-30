"""Reproduce the static social card with the already reviewed Onest font.

Requires Pillow; does not fetch resources or install dependencies.
"""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT_SHA256 = "966c5c29b4755da84b6854d5c21dd4eaa2420225d0e9874de602de176d4a9f31"
PAPER, INK, MUTED, BLUE, LINE = "#f7f9fc", "#14233d", "#506079", "#1746d1", "#cbd4e2"


def generate(font_path: Path, output: Path) -> None:
    """Render only the fixed card, rejecting a different source font."""
    if hashlib.sha256(font_path.read_bytes()).hexdigest() != FONT_SHA256:
        raise ValueError("Expected the reviewed, unmodified Onest variable TTF")
    image = Image.new("RGB", (1200, 630), PAPER)
    draw = ImageDraw.Draw(image)

    def text(x: int, y: int, value: str, size: int, weight: int, color: str) -> None:
        font = ImageFont.truetype(str(font_path), size=size)
        font.set_variation_by_axes([weight])
        bounds = draw.textbbox((x, y), value, font=font, anchor="lt")
        assert 0 <= bounds[0] < bounds[2] <= 1200
        assert 0 <= bounds[1] < bounds[3] <= 630
        draw.text((x, y), value, font=font, fill=color, anchor="lt")

    draw.rectangle((0, 0, 1199, 7), fill=BLUE)
    draw.rectangle((84, 67, 119, 102), fill=BLUE)
    text(92, 73, "X", 23, 600, "#ffffff")
    text(138, 74, "CONTEXT X-RAY AUDIT", 22, 600, INK)
    text(80, 175, "Context X-Ray", 94, 600, INK)
    text(80, 287, "Audit", 94, 600, BLUE)
    text(84, 427, "See. Review. Improve what you control.", 32, 400, INK)
    draw.line((84, 522, 1116, 522), fill=LINE, width=2)
    text(84, 553, "Local Python CLI · offline review workbook", 20, 400, MUTED)
    text(731, 555, "sandeshbagmare.github.io/context-xray/", 18, 400, MUTED)
    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output, format="PNG", optimize=True)
    with Image.open(output) as saved:
        assert saved.format == "PNG" and saved.size == (1200, 630)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("font", type=Path)
    parser.add_argument("output", type=Path)
    arguments = parser.parse_args()
    generate(arguments.font, arguments.output)
