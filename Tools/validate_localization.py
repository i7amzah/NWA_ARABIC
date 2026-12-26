#!/usr/bin/env python3
"""Validate NWA Arabic localization and cosmetic manifests."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = ROOT / "Localization" / "ar" / "strings.json"
EN = ROOT / "Localization" / "en" / "strings.json"
OUTFITS = ROOT / "Cosmetics" / "Outfits" / "outfits.json"
EFFECTS = ROOT / "Cosmetics" / "Effects" / "effects.json"


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as stream:
        return json.load(stream)


def load_localization(path: Path):
    data = load_json(path)
    if not isinstance(data.get("strings"), dict):
        raise ValueError(f"{path}: 'strings' must be a JSON object")
    return data


def validate_unique_ids(items, label):
    ids = [item.get("id") for item in items]
    if any(not isinstance(item_id, str) or not item_id.strip() for item_id in ids):
        raise ValueError(f"{label}: every item must have a non-empty string id")
    if len(ids) != len(set(ids)):
        raise ValueError(f"{label}: duplicate IDs found")


def main() -> int:
    try:
        ar = load_localization(AR)
        en = load_localization(EN)
        outfits = load_json(OUTFITS)
        effects = load_json(EFFECTS)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: {exc}")
        return 1

    ar_keys = set(ar["strings"])
    en_keys = set(en["strings"])
    missing_ar = sorted(en_keys - ar_keys)
    missing_en = sorted(ar_keys - en_keys)

    if missing_ar or missing_en:
        if missing_ar:
            print("Missing Arabic keys:", ", ".join(missing_ar))
        if missing_en:
            print("Missing English reference keys:", ", ".join(missing_en))
        return 1

    empty = sorted(
        key for key, value in ar["strings"].items()
        if not isinstance(value, str) or not value.strip()
    )
    if empty:
        print("Empty or invalid Arabic values:", ", ".join(empty))
        return 1

    outfit_items = outfits.get("outfits")
    effect_items = effects.get("effects")
    if not isinstance(outfit_items, list) or not isinstance(effect_items, list):
        raise ValueError("Cosmetic manifests must contain outfits/effects arrays")

    validate_unique_ids(outfit_items, "Outfits")
    validate_unique_ids(effect_items, "Effects")

    if len(outfit_items) != 4:
        raise ValueError(f"Expected 4 planned NWA outfits; found {len(outfit_items)}")
    if outfits.get("role_visibility_rule") != (
        "All outfits are available to all roles; no role-specific visual distinction."
    ):
        raise ValueError("Outfits must remain available to every role")
    if effects.get("non_graphic") is not True:
        raise ValueError("Cosmetic effects must be marked non_graphic")
    if effects.get("must_not_reveal_role") is not True:
        raise ValueError("Cosmetic effects must not reveal player role")

    print(
        f"OK: {len(ar_keys)} localization keys, "
        f"{len(outfit_items)} outfits, {len(effect_items)} effects."
    )
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except ValueError as exc:
        print(f"ERROR: {exc}")
        sys.exit(1)
