#!/usr/bin/env python3
"""Render presentation-only PNG previews from the original NWA outfit SVG masters.

These previews are for visual review only. They are not game sprites, atlases,
or verified Among Us runtime assets.
"""
from __future__ import annotations

import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTFITS = (
    ("NWA_OUTFIT_001", "black-edition.svg"),
    ("NWA_OUTFIT_002", "reverse-edition.svg"),
    ("NWA_OUTFIT_003", "shadow-edition.svg"),
    ("NWA_OUTFIT_004", "gray-edition.svg"),
)
PREVIEW_SIZE = 1024


def render_previews(output_dir: Path, renderer=None) -> list[Path]:
    if renderer is None:
        try:
            import cairosvg
        except ImportError as exc:
            raise RuntimeError(
                "CairoSVG is required. Install the pinned preview dependency first."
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
