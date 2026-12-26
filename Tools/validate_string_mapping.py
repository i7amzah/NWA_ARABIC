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
INVENTORY = ROOT / "Docs/STRINGNAMES-INVENTORY-BUILD-26576233.json"
EXPECTED_TARGET = {"steam_app_id": 945360, "steam_build_id": "26576233"}
IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def load(path):
    with path.open("r", encoding="utf-8") as stream:
        return json.load(stream)


def validate(ar, en, data, inventory):
    """Return (error, summary); an empty error means all structural checks passed."""
    if not isinstance(ar, dict) or not isinstance(en, dict):
        return "Arabic and English catalogs must be objects.", None
    if not isinstance(data, dict):
        return "mapping document must be an object.", None
    target = data.get("target")
    if not isinstance(target, dict) or target.get("steam_app_id") != 945360 or str(target.get("steam_build_id")) != "26576233":
        return "mapping target must match Steam App 945360 / Build 26576233.", None
    if not isinstance(inventory, dict):
        return "target-build StringNames inventory is missing or malformed.", None
    inventory_target = inventory.get("target")
    if not isinstance(inventory_target, dict) or inventory_target.get("steam_app_id") != 945360 or str(inventory_target.get("steam_build_id")) != "26576233":
        return "inventory target must explicitly match Steam App 945360 / Build 26576233.", None

    entries = data.get("mappings")
    if not isinstance(entries, dict) or set(entries) != set(ar) or set(ar) != set(en):
        return "mapping, Arabic, and English key sets must match exactly.", None

    inventory_names = inventory.get("enum_fields")
    if not isinstance(inventory_names, list) or not all(isinstance(name, str) for name in inventory_names):
        return "target-build StringNames inventory is missing or malformed.", None
    inventory_set = set(inventory_names)
    if len(inventory_set) != len(inventory_names):
        return "target-build inventory contains duplicate identifiers.", None
    if type(inventory.get("count")) is not int or inventory["count"] != len(inventory_names):
        return "target-build inventory count does not match enum fields.", None

    used = {}
    verified = 0
    candidates = 0
    for key, record in entries.items():
        if not isinstance(record, dict):
            return f"{key}: mapping record must be an object.", None
        value = record.get("game_string_name")
        status = record.get("review_status")
        if value is None:
            if status != "unverified":
                return f"{key}: null mapping must remain marked unverified.", None
            continue
        if not isinstance(value, str) or not IDENTIFIER.fullmatch(value):
            return f"{key}: invalid StringNames identifier.", None
        if status not in {"verified", "candidate"}:
            return f"{key}: populated mapping must be marked verified or candidate.", None
        if value not in inventory_set:
            return f"{key}: {value} is absent from the target-build inventory.", None
        if value in used:
            return f"duplicate game identifier {value}: {used[value]} and {key}", None
        used[value] = key
        if status == "verified":
            verified += 1
        else:
            candidates += 1

    unverified = len(entries) - verified - candidates
    return "", {
        "total": len(entries),
        "verified": verified,
        "candidates": candidates,
        "unverified": unverified,
    }


def main():
    try:
        ar = load(AR)["strings"]
        en = load(EN)["strings"]
        data = load(MAPPING)
        inventory = load(INVENTORY)
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        print(f"ERROR: {exc}")
        return 1

    error, summary = validate(ar, en, data, inventory)
    if error:
        print(f"ERROR: {error}")
        return 1
    print(
        f"OK: {summary['total']} source IDs covered; "
        f"{summary['verified']} verified mappings; "
        f"{summary['candidates']} candidate mappings; "
        f"{summary['unverified']} awaiting target-build inventory/review."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
