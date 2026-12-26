#!/usr/bin/env python3
"""Validate that the NWA visual preview references every expected master exactly once."""
from html.parser import HTMLParser
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
PREVIEW = ROOT / "Artwork" / "preview.html"
EXPECTED = {
    "Masters/Outfits/black-edition.svg",
    "Masters/Outfits/reverse-edition.svg",
    "Masters/Outfits/shadow-edition.svg",
    "Masters/Outfits/gray-edition.svg",
    "Masters/Effects/silver-flash.svg",
    "Masters/Effects/light-pulse.svg",
    "Masters/Effects/gray-smoke.svg",
    "Masters/Effects/digital-dissolve.svg",
    "Masters/Effects/nwa-crown.svg",
}

class PreviewParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.images = []
        self.errors = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() != "img":
            return
        values = dict(attrs)
        src = values.get("src", "")
        alt = values.get("alt", "").strip()
        if not src:
            self.errors.append("preview image is missing src")
        else:
            self.images.append(src)
        if not alt:
            self.errors.append(f"preview image {src or '<unknown>'} is missing alt text")


def main():
    if not PREVIEW.is_file():
        print("Preview validation FAILED: Artwork/preview.html is missing")
        return 1

    parser = PreviewParser()
    try:
        parser.feed(PREVIEW.read_text(encoding="utf-8"))
        parser.close()
    except (OSError, ValueError) as exc:
        print(f"Preview validation FAILED: cannot parse preview HTML ({exc})")
        return 1

    errors = list(parser.errors)
    actual = parser.images
    if len(actual) != 9:
        errors.append(f"expected exactly 9 preview images, found {len(actual)}")
    if len(actual) != len(set(actual)):
        errors.append("preview image paths must be unique")

    actual_set = set(actual)
    for path in sorted(EXPECTED - actual_set):
        errors.append(f"preview is missing image reference: {path}")
    for path in sorted(actual_set - EXPECTED):
        errors.append(f"preview contains unexpected image reference: {path}")

    for relative in actual:
        candidate = (PREVIEW.parent / relative).resolve()
        if not candidate.is_relative_to(ROOT):
            errors.append(f"preview path escapes repository: {relative}")
        elif not candidate.is_file():
            errors.append(f"preview target does not exist: Artwork/{relative}")

    if errors:
        print("Preview validation FAILED")
        for error in errors:
            print(f"- {error}")
        return 1

    print("Preview validation passed: all 4 outfits and 5 effects are referenced exactly once.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
