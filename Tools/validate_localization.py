#!/usr/bin/env python3
"""Validate NWA Arabic localization JSON files and key parity."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = ROOT / "Localization" / "ar" / "strings.json"
EN = ROOT / "Localization" / "en" / "strings.json"


def load(path: Path):
    with path.open("r", encoding="utf-8") as stream:
        data = json.load(stream)
    if not isinstance(data.get("strings"), dict):
        raise ValueError(f"{path}: 'strings' must be a JSON object")
    return data


def main() -> int:
    try:
        ar = load(AR)
        en = load(EN)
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

    empty = sorted(key for key, value in ar["strings"].items()
                   if not isinstance(value, str) or not value.strip())
    if empty:
        print("Empty or invalid Arabic values:", ", ".join(empty))
        return 1

    print(f"OK: {len(ar_keys)} localization keys; JSON is valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
