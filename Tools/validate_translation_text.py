#!/usr/bin/env python3
"""Check translation safety invariants before runtime integration."""

import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AR = ROOT / "Localization/ar/strings.json"
EN = ROOT / "Localization/en/strings.json"
TOKEN = re.compile(r"\{\{?\s*[A-Za-z_][A-Za-z0-9_.-]*\s*\}\}?|%[0-9]*[sdif]|\{[0-9]+\}")


def load(path):
    with path.open("r", encoding="utf-8") as stream:
        return json.load(stream)


def tokens(value):
    return sorted(TOKEN.findall(value))


def main():
    try:
        ar = load(AR)["strings"]
        en = load(EN)["strings"]
    except (OSError, json.JSONDecodeError, KeyError, TypeError) as exc:
        print(f"ERROR: {exc}")
        return 1

    if set(ar) != set(en):
        print("ERROR: Arabic and English key sets differ.")
        return 1

    errors = []
    for key in sorted(ar):
        av, ev = ar[key], en[key]
        if not isinstance(av, str) or not isinstance(ev, str):
            errors.append(f"{key}: values must be strings")
            continue
        if tokens(av) != tokens(ev):
            errors.append(f"{key}: placeholder mismatch; EN={tokens(ev)!r}, AR={tokens(av)!r}")
        if any(unicodedata.category(ch) in {"Cc", "Cs"} and ch not in "\n\t" for ch in av):
            errors.append(f"{key}: Arabic value contains a control or surrogate character")
        if av and not any("\u0600" <= ch <= "\u06ff" for ch in av):
            print(f"NOTICE: {key}: no Arabic-block character (may be a proper noun, number, or symbol)")

    if errors:
        print("ERROR: translation QA failed:")
        for item in errors:
            print(" - " + item)
        return 1

    print(f"OK: {len(ar)} entries; placeholder parity and Unicode safety passed.")
    print("NOTE: this static check cannot verify Arabic shaping, bidirectional display, font coverage, or UI layout.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
