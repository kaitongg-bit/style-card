#!/usr/bin/env python3
"""
Extract a hex color palette from an image using Pillow's median-cut quantizer.

Usage:
    python3 extract_palette.py <image_path> [n_colors=8]

Output:
    JSON line:  {"palette_hex": ["#xxxxxx", ...], "n": <int>, "source": "<path>"}

The palette is sorted by pixel-area frequency (largest first).

Requires: pillow  (pip install pillow)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def extract_palette(image_path: str, n_colors: int = 8) -> list[str]:
    try:
        from PIL import Image
    except ImportError:
        print(
            json.dumps({"error": "Pillow not installed. Run: pip install pillow"}),
            file=sys.stderr,
        )
        sys.exit(2)

    img = Image.open(image_path).convert("RGB")
    # Downsample for speed; quality stays acceptable for palette extraction.
    img.thumbnail((512, 512))

    quantized = img.quantize(colors=n_colors, method=Image.Quantize.MEDIANCUT)
    palette = quantized.getpalette()  # flat list [r,g,b,r,g,b,...]
    color_counts = quantized.getcolors()  # [(count, index), ...]

    if not color_counts or not palette:
        return []

    # Sort by frequency descending
    color_counts.sort(key=lambda x: x[0], reverse=True)

    hex_palette: list[str] = []
    for _count, index in color_counts[:n_colors]:
        r, g, b = palette[index * 3 : index * 3 + 3]
        hex_palette.append(f"#{r:02x}{g:02x}{b:02x}")

    return hex_palette


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: extract_palette.py <image_path> [n_colors=8]", file=sys.stderr)
        sys.exit(1)

    image_path = sys.argv[1]
    n = int(sys.argv[2]) if len(sys.argv) >= 3 else 8

    if not Path(image_path).is_file():
        print(json.dumps({"error": f"file not found: {image_path}"}), file=sys.stderr)
        sys.exit(1)

    palette = extract_palette(image_path, n)
    print(json.dumps({"palette_hex": palette, "n": len(palette), "source": image_path}, ensure_ascii=False))


if __name__ == "__main__":
    main()
