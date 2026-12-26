#!/usr/bin/env python3
"""Validate original NWA Arabic SVG concept artwork using Python's standard library."""

from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUTFITS = ROOT / "Artwork" / "Concepts" / "Outfits"
EFFECTS = ROOT / "Artwork" / "Concepts" / "Effects"
EXPECTED = {
    OUTFITS: {
        "black-edition.svg",
        "reverse-edition.svg",
        "shadow-edition.svg",
        "gray-edition.svg",
    },
    EFFECTS: {
        "silver-flash.svg",
        "light-pulse.svg",
        "gray-smoke.svg",
        "digital-dissolve.svg",
        "nwa-crown.svg",
    },
}
SVG_NS = "{http://www.w3.org/2000/svg}"


def validate_file(path: Path) -> list[str]:
    errors = []
    try:
        tree = ET.parse(path)
    except (ET.ParseError, OSError) as exc:
        return [f"{path.relative_to(ROOT)}: invalid XML ({exc})"]

    root = tree.getroot()
    if root.tag != SVG_NS + "svg":
        errors.append(f"{path.relative_to(ROOT)}: root element is not SVG")
    if root.get("viewBox") != "0 0 512 512":
        errors.append(f"{path.relative_to(ROOT)}: expected viewBox 0 0 512 512")

    source = path.read_text(encoding="utf-8")
    if re.search(r"<script\b|\bon[a-z]+\s*=|javascript:|https?://", source, re.I):
        errors.append(f"{path.relative_to(ROOT)}: scripts, event handlers, and external URLs are not allowed")
    if not any(node.tag == SVG_NS + "title" and (node.text or "").strip() for node in root):
        errors.append(f"{path.relative_to(ROOT)}: missing accessible title")

    return errors


def main() -> int:
    errors = []
    checked = 0
    for folder, expected in EXPECTED.items():
        actual = {p.name for p in folder.glob("*.svg")}
        missing = sorted(expected - actual)
        unexpected = sorted(actual - expected)
        if missing:
            errors.append(f"{folder.relative_to(ROOT)}: missing files: {', '.join(missing)}")
        if unexpected:
            errors.append(f"{folder.relative_to(ROOT)}: unexpected SVG files: {', '.join(unexpected)}")
        for name in sorted(expected & actual):
            checked += 1
            errors.extend(validate_file(folder / name))

    if errors:
        print("Artwork validation FAILED")
        print("\n".join(f"- {error}" for error in errors))
        return 1

    print(f"Artwork validation passed: {checked} SVG concept files checked.")
    print("Note: this validates source artwork only, not in-game sprite compatibility.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
