#!/usr/bin/env python3
"""Validate the NWA semantic-to-StringNames mapping scaffold without inventing game IDs."""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = ROOT / "Localization/ar/strings.json"
EN = ROOT / "Localization/en/strings.json"
MAPPING = ROOT / "Localization/mappings/semantic-to-game-strings.json"


def load(path):
    with path.open("r", encoding="utf-8") as stream:
        return json.load(stream)


def main():
    try:
        ar = load(AR)["strings"]
        en = load(EN)["strings"]
        data = load(MAPPING)
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        print(f"ERROR: {exc}")
        return 1

    target = data.get("target")
    if not isinstance(target, dict) or target.get("steam_app_id") != 945360 or str(target.get("steam_build_id")) != "26576233":
        print("ERROR: mapping target must match Steam App 945360 / Build 26576233.")
        return 1

    entries = data.get("mappings")
    if not isinstance(entries, dict) or set(entries) != set(ar) or set(ar) != set(en):
        print("ERROR: mapping, Arabic, and English key sets must match exactly.")
        return 1

    used = {}
    mapped = 0
    for key, record in entries.items():
        if not isinstance(record, dict):
            print(f"ERROR: {key}: mapping record must be an object.")
            return 1
        value = record.get("game_string_name")
        status = record.get("review_status")
        if value is None:
            if status != "unverified":
                print(f"ERROR: {key}: null mapping must remain marked unverified.")
                return 1
            continue
        if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", value):
            print(f"ERROR: {key}: invalid StringNames identifier.")
            return 1
        if status != "verified":
            print(f"ERROR: {key}: populated mapping must be marked verified.")
            return 1
        if value in used:
            print(f"ERROR: duplicate game identifier {value}: {used[value]} and {key}")
            return 1
        used[value] = key
        mapped += 1

    print(f"OK: {len(entries)} source IDs covered; {mapped} verified mappings; {len(entries)-mapped} awaiting target-build inventory.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
