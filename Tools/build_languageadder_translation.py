#!/usr/bin/env python3
"""Build a LanguageAdder Translation.json from NWA source strings and a verified mapping."""

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_AR = ROOT / "Localization/ar/strings.json"
DEFAULT_EN = ROOT / "Localization/en/strings.json"
DEFAULT_MAP = ROOT / "Localization/mappings/semantic-to-game-strings.json"


def read_json(path: Path):
    with path.open("r", encoding="utf-8") as stream:
        return json.load(stream)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", type=Path, required=True,
                        help="LanguageAdder-generated Translation.json for the target build")
    parser.add_argument("--output", type=Path, required=True,
                        help="Output path for generated LanguageAdder Translation.json")
    parser.add_argument("--arabic", type=Path, default=DEFAULT_AR)
    parser.add_argument("--english", type=Path, default=DEFAULT_EN)
    parser.add_argument("--mapping", type=Path, default=DEFAULT_MAP)
    args = parser.parse_args()

    try:
        ar = read_json(args.arabic)["strings"]
        en = read_json(args.english)["strings"]
        mapping = read_json(args.mapping)
        inventory = read_json(args.inventory)
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        print(f"ERROR: unable to read required JSON: {exc}")
        return 2

    if set(ar) != set(en):
        print("ERROR: Arabic and English source catalogs have different keys.")
        return 2
    target = mapping.get("target")
    if not isinstance(target, dict) or target.get("steam_app_id") != 945360 or str(target.get("steam_build_id")) != "26576233":
        print("ERROR: mapping target must explicitly match Steam App 945360 / Build 26576233.")
        return 2
    entries = mapping.get("mappings")
    if not isinstance(entries, dict) or set(entries) != set(ar):
        print("ERROR: mapping keys must exactly match the source catalog.")
        return 2
    if not isinstance(inventory, dict):
        print("ERROR: inventory must be a JSON object.")
        return 2
    if isinstance(inventory.get("Base Language"), str):
        if inventory["Base Language"] != "English":
            print("ERROR: LanguageAdder dump must use Base Language=English.")
            return 2
        game_names = set(inventory) - {"Base Language"}
        base_language = inventory["Base Language"]
        inventory_kind = "LanguageAdder dump"
    elif isinstance(inventory.get("enum_fields"), list) and all(
        isinstance(name, str) and re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name)
        for name in inventory["enum_fields"]
    ):
        inventory_target = inventory.get("target", {})
        if (
            not isinstance(inventory_target, dict)
            or inventory_target.get("steam_app_id") != 945360
            or str(inventory_target.get("steam_build_id")) != "26576233"
        ):
            print("ERROR: metadata inventory must explicitly match Steam App 945360 / Build 26576233.")
            return 2
        game_names = set(inventory["enum_fields"])
        if len(game_names) != len(inventory["enum_fields"]):
            print("ERROR: metadata inventory contains duplicate identifiers.")
            return 2
        if type(inventory.get("count")) is not int or inventory["count"] != len(game_names):
            print("ERROR: metadata inventory count does not match enum fields.")
            return 2
        base_language = "English"
        inventory_kind = "target-build metadata inventory"
    else:
        print("ERROR: inventory must be a LanguageAdder dump or a target-build enum_fields inventory.")
        return 2
    output = {"Base Language": base_language}
    used = {}
    unmapped = []
    errors = []

    for semantic_id, source_value in ar.items():
        record = entries[semantic_id]
        if not isinstance(record, dict):
            errors.append(f"{semantic_id}: mapping record must be an object")
            continue
        game_name = record.get("game_string_name")
        if game_name is None and record.get("review_status") != "unverified":
            errors.append(f"{semantic_id}: null mapping must remain unverified")
            continue
        if game_name is not None and (not isinstance(game_name, str) or not game_name):
            errors.append(f"{semantic_id}: invalid empty or non-string mapping")
            continue
        if game_name and record.get("review_status") != "verified":
            errors.append(f"{semantic_id}: populated mapping must have review_status='verified'")
            continue
        if not game_name:
            unmapped.append(semantic_id)
            continue
        if not isinstance(game_name, str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", game_name):
            errors.append(f"{semantic_id}: invalid StringNames identifier {game_name!r}")
            continue
        if game_name not in game_names:
            errors.append(f"{semantic_id}: {game_name} is absent from supplied target-build inventory")
            continue
        if game_name in used:
            errors.append(f"{semantic_id}: duplicate mapping; already used by {used[game_name]}")
            continue
        if not isinstance(source_value, str) or not source_value.strip():
            errors.append(f"{semantic_id}: Arabic source value is empty or invalid")
            continue
        output[game_name] = source_value
        used[game_name] = semantic_id

    if errors:
        print("ERROR: mapping validation failed:")
        for item in errors:
            print(" - " + item)
        return 2

    if unmapped:
        print(f"WARNING: {len(unmapped)} source keys remain unmapped:")
        for key in unmapped:
            print(" - " + key)

    if not used:
        print("ERROR: no verified mappings exist; refusing to generate an empty translation pack.")
        return 2

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(output, stream, ensure_ascii=False, indent=2)
        stream.write("\n")

    print(f"OK: generated {len(used)} verified Arabic entries from {inventory_kind}; {len(unmapped)} remain unmapped.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
