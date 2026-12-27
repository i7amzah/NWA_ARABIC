"""Check provisional NWA hat PNG exports before integration.

Usage: python Tests/check_hat_exports.py <directory>
Expected layout: gray-jersey-cap.main.png, etc.
This checks PNG headers only, not artwork, pivots or game compatibility.
"""
import argparse
from pathlib import Path
import struct
import sys

CAPS = ("gray-jersey-cap", "black-streetwear-cap")
VIEWS = ("main", "back", "left-main", "left-back", "climb", "floor",
         "left-climb", "left-floor")
SIGNATURE = b"\\x89PNG\\r\\n\\x1a\\n"
VALID_DEPTHS = {
    0: (1, 2, 4, 8, 16),
    2: (8, 16),
    4: (8, 16),
    6: (8, 16),
}


def inspect_png(path):
    with path.open("rb") as stream:
        header = stream.read(33)
    if len(header) < 33 or header[:8] != SIGNATURE or header[12:16] != b"IHDR":
        raise ValueError("not a PNG with a valid IHDR header")
    width, height, depth, color, compression, filtering, interlace = struct.unpack(
        ">IIBBBBB", header[16:29])
    if not width or not height:
        raise ValueError("invalid dimensions")
    if color not in (4, 6):
        raise ValueError("expected grayscale-alpha or RGBA PNG")
    if depth not in VALID_DEPTHS[color]:
        raise ValueError("invalid bit depth for PNG color type")
    if compression != 0 or filtering != 0 or interlace not in (0, 1):
        raise ValueError("invalid PNG IHDR encoding fields")
    return width, height, depth


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    errors = 0
    for cap in CAPS:
        for view in VIEWS:
            path = args.directory / f"{cap}.{view}.png"
            try:
                width, height, depth = inspect_png(path)
                print(f"OK {path.name}: {width}x{height}, {depth}-bit")
            except (OSError, ValueError) as exc:
                errors += 1
                print(f"ERROR {path.name}: {exc}")
    print("Header checks only; visual and in-game review still required.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
