#!/usr/bin/env python3
"""Convert user-supplied artwork to Daily Red's offline title asset."""
import argparse
from pathlib import Path
from PIL import Image, ImageOps

WIDTH, HEIGHT = 375, 320

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path, help="Local source image (PNG, JPEG, WebP, etc.)")
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).resolve().parents[1] / "dist/.dailyred/title-menu.rgb565")
    args = parser.parse_args()
    with Image.open(args.image) as source:
        image = ImageOps.fit(ImageOps.exif_transpose(source).convert("RGB"),
                             (WIDTH, HEIGHT), method=Image.Resampling.LANCZOS)
    pixels = bytearray()
    for r, g, b in image.getdata():
        value = ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)
        pixels.extend(value.to_bytes(2, "little"))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(pixels)
    print(f"{args.output}: {WIDTH}x{HEIGHT}, {len(pixels)} bytes")

if __name__ == "__main__":
    main()
