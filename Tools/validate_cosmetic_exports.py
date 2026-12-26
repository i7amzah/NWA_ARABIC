#!/usr/bin/env python3
"""Validate the NWA cosmetic export manifest and any declared PNG exports.

Uses only the Python standard library. Unknown game-specific dimensions remain
unset until verified against the target framework/build.
"""
from __future__ import annotations

import hashlib
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "Artwork" / "Exports" / "export-manifest.json"
EXPECTED_IDS = {
    "NWA_OUTFIT_001", "NWA_OUTFIT_002",
    "NWA_OUTFIT_003", "NWA_OUTFIT_004",
}
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_info(path: Path) -> tuple[int, int, int]:
    data = path.read_bytes()
    if len(data) < 29 or data[:8] != PNG_SIGNATURE:
        raise ValueError("not a valid PNG header")
    if data[12:16] != b"IHDR":
        raise ValueError("PNG is missing its IHDR chunk")
    width, height, bit_depth, color_type = struct.unpack(">IIBB", data[16:26])
    if width <= 0 or height <= 0:
        raise ValueError("PNG dimensions must be positive")
    # PNG color types 4 and 6 contain alpha; palette PNG (3) may use tRNS.
    has_alpha = color_type in (4, 6) or (color_type == 3 and b"tRNS" in data)
    return width, height, int(has_alpha)


def validate() -> list[str]:
    errors: list[str] = []
    try:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"export manifest is unreadable: {exc}"]

    target = manifest.get("target", {})
    if target.get("steam_app_id") != 945360 or target.get("steam_build_id") != 26576233:
        errors.append("target must remain Steam App 945360 / Build 26576233")
    if target.get("compatibility_verified") is not False:
        errors.append("framework compatibility must remain unverified until proven")

    rules = manifest.get("verified_export_rules", {})
    if rules.get("format") != "PNG" or rules.get("alpha_required") is not True:
        errors.append("export rules must specify PNG with alpha")
    # These are intentionally unknown. Never silently substitute another
    # framework's dimensions or guessed Unity import settings.
    for key in ("width", "height", "pixels_per_unit", "pivot", "animation_layout"):
        if rules.get(key) is not None:
            errors.append(f"verified_export_rules.{key} must remain null until evidence is recorded")

    outfits = manifest.get("outfits", [])
    ids = [item.get("id") for item in outfits]
    if set(ids) != EXPECTED_IDS or len(ids) != len(EXPECTED_IDS):
        errors.append("manifest must contain each of the four agreed outfit IDs exactly once")

    for item in outfits:
        asset_id = item.get("id", "<missing>")
        status = item.get("status")
        file_value = item.get("file")
        source_svg = item.get("source_svg")
        planned_export_path = item.get("planned_export_path")
        if not isinstance(source_svg, str) or not source_svg.startswith("Artwork/Masters/Outfits/"):
            errors.append(f"{asset_id}: source_svg must point to an outfit visual master")
        else:
            source_path = (ROOT / source_svg).resolve()
            if not source_path.is_relative_to(ROOT) or not source_path.is_file() or source_path.suffix.lower() != ".svg":
                errors.append(f"{asset_id}: source SVG is missing, invalid, or escapes repository")
        expected_export_path = f"Artwork/Exports/Outfits/{asset_id}.png"
        if planned_export_path != expected_export_path:
            errors.append(f"{asset_id}: planned_export_path must be {expected_export_path}")
        if status == "not_exported":
            for key in ("file", "width", "height", "sha256"):
                if item.get(key) is not None:
                    errors.append(f"{asset_id}: {key} must be null while status is not_exported")
            continue
        if status != "exported_pending_review":
            errors.append(f"{asset_id}: unsupported export status {status!r}")
            continue
        if not isinstance(file_value, str) or not file_value.startswith("Artwork/Exports/"):
            errors.append(f"{asset_id}: export file must be inside Artwork/Exports/")
            continue
        candidate = (ROOT / file_value).resolve()
        if not candidate.is_relative_to(ROOT) or not candidate.is_file():
            errors.append(f"{asset_id}: export file is missing or escapes repository")
            continue
        if candidate.suffix.lower() != ".png":
            errors.append(f"{asset_id}: runtime export must be PNG")
            continue
        try:
            width, height, has_alpha = png_info(candidate)
        except (OSError, ValueError) as exc:
            errors.append(f"{asset_id}: {exc}")
            continue
        if item.get("width") != width or item.get("height") != height:
            errors.append(f"{asset_id}: recorded dimensions do not match PNG header")
        if rules.get("width") is not None and width != rules["width"]:
            errors.append(f"{asset_id}: width does not match verified export rules")
        if rules.get("height") is not None and height != rules["height"]:
            errors.append(f"{asset_id}: height does not match verified export rules")
        if rules.get("alpha_required") is True and not has_alpha:
            errors.append(f"{asset_id}: PNG does not contain an alpha channel")
        expected_hash = item.get("sha256")
        actual_hash = hashlib.sha256(candidate.read_bytes()).hexdigest()
        if not isinstance(expected_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_hash):
            errors.append(f"{asset_id}: missing valid SHA-256 checksum")
        elif expected_hash != actual_hash:
            errors.append(f"{asset_id}: SHA-256 checksum mismatch")

    return errors


def main() -> int:
    errors = validate()
    if errors:
        print("Cosmetic export validation FAILED")
        print("\n".join(f"- {error}" for error in errors))
        return 1
    print("Cosmetic export manifest validation passed.")
    print("No game-specific dimensions or runtime exports are being assumed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
