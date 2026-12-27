#!/usr/bin/env python3
"""Render presentation-only PNG previews from the original NWA outfit SVG masters.

These previews are for visual review only. They are not game sprites, atlases,
or verified Among Us runtime assets.
"""
from __future__ import annotations

import argparse
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTFITS = (
    ("NWA_OUTFIT_001", "black-edition.svg"),
    ("NWA_OUTFIT_002", "reverse-edition.svg"),
    ("NWA_OUTFIT_003", "shadow-edition.svg"),
    ("NWA_OUTFIT_004", "gray-edition.svg"),
)
PREVIEW_SIZE = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def validate_preview_png(path: Path) -> None:
    """Reject incomplete or corrupt PNGs and previews with unexpected dimensions."""
    try:
        data = path.read_bytes()
    except OSError as exc:
        raise RuntimeError(f"Cannot read rendered preview: {path}") from exc

    if not data.startswith(PNG_SIGNATURE):
        raise RuntimeError(f"Renderer output is not a valid PNG: {path}")

    offset = len(PNG_SIGNATURE)
    seen_ihdr = False
    seen_idat = False
    seen_iend = False
    dimensions = None
    bit_depth = color_type = compression = filter_method = interlace = None
    image_data = bytearray()
    idat_sequence_ended = False

    while offset < len(data):
        if len(data) - offset < 12:
            raise RuntimeError(f"Truncated PNG chunk: {path}")

        length = struct.unpack(">I", data[offset:offset + 4])[0]
        chunk_type = data[offset + 4:offset + 8]
        chunk_end = offset + 12 + length
        if chunk_end > len(data):
            raise RuntimeError(f"Truncated PNG chunk data: {path}")

        chunk_data = data[offset + 8:offset + 8 + length]
        expected_crc = struct.unpack(">I", data[offset + 8 + length:chunk_end])[0]
        actual_crc = zlib.crc32(chunk_type + chunk_data) & 0xFFFFFFFF
        if actual_crc != expected_crc:
            raise RuntimeError(f"PNG chunk checksum mismatch: {path}")

        if not seen_ihdr:
            if chunk_type != b"IHDR" or length != 13:
                raise RuntimeError(f"PNG is missing a valid IHDR chunk: {path}")
            dimensions = struct.unpack(">II", chunk_data[:8])
            bit_depth, color_type, compression, filter_method, interlace = chunk_data[8:13]
            seen_ihdr = True
        elif chunk_type == b"IHDR":
            raise RuntimeError(f"PNG contains multiple IHDR chunks: {path}")

        if seen_idat and chunk_type not in (b"IDAT", b"IEND"):
            idat_sequence_ended = True
        if chunk_type == b"IDAT":
            if idat_sequence_ended:
                raise RuntimeError(f"PNG IDAT chunks must be consecutive: {path}")
            seen_idat = True
            image_data.extend(chunk_data)
        if chunk_type == b"IEND":
            if length != 0:
                raise RuntimeError(f"PNG IEND chunk is invalid: {path}")
            seen_iend = True
            offset = chunk_end
            break

        offset = chunk_end

    if not (seen_ihdr and seen_idat and seen_iend) or offset != len(data):
        raise RuntimeError(f"PNG is incomplete or contains trailing data: {path}")

    if (bit_depth, color_type, compression, filter_method, interlace) != (8, 6, 0, 0, 0):
        raise RuntimeError(f"Preview PNG must use non-interlaced 8-bit RGBA encoding: {path}")

    width, height = dimensions
    try:
        decompressor = zlib.decompressobj()
        decoded = decompressor.decompress(bytes(image_data))
        decoded += decompressor.flush()
    except zlib.error as exc:
        raise RuntimeError(f"Preview PNG image data cannot be decompressed: {path}") from exc
    if not decompressor.eof or decompressor.unused_data or decompressor.unconsumed_tail:
        raise RuntimeError(f"Preview PNG image data has an incomplete or trailing zlib stream: {path}")
    expected_size = height * (1 + width * 4)
    if len(decoded) != expected_size:
        raise RuntimeError(f"Preview PNG image data has an unexpected decoded size: {path}")
    if any(decoded[row * (1 + width * 4)] > 4 for row in range(height)):
        raise RuntimeError(f"Preview PNG contains an invalid scanline filter: {path}")

    if dimensions != (PREVIEW_SIZE, PREVIEW_SIZE):
        width, height = dimensions
        raise RuntimeError(
            f"Preview has unexpected dimensions {width}x{height}: {path}"
        )


def render_previews(output_dir: Path, renderer=None) -> list[Path]:
    if renderer is None:
        try:
            import cairosvg
        except ImportError as exc:
            raise RuntimeError(
                "CairoSVG is required. Install it in the Python environment before rendering previews."
            ) from exc
        renderer = cairosvg.svg2png

    output_dir.mkdir(parents=True, exist_ok=True)
    outputs = []
    for outfit_id, filename in OUTFITS:
        source = ROOT / "Artwork" / "Masters" / "Outfits" / filename
        if not source.is_file():
            raise FileNotFoundError(f"Missing visual master: {source}")
        destination = output_dir / f"{outfit_id}-preview.png"
        renderer(
            url=str(source),
            write_to=str(destination),
            output_width=PREVIEW_SIZE,
            output_height=PREVIEW_SIZE,
        )
        if not destination.is_file() or destination.stat().st_size == 0:
            raise RuntimeError(f"Renderer did not create a valid preview: {destination}")
        validate_preview_png(destination)
        outputs.append(destination)
    return outputs


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    try:
        outputs = render_previews(args.output_dir)
    except (OSError, RuntimeError) as exc:
        parser.error(str(exc))
    for path in outputs:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
