#!/usr/bin/env python3
"""Normalize a StringNameUtils JSON dump for the NWA LanguageAdder pipeline.

This is an independent data converter; it does not include or depend on StringNameUtils.
Only use a dump produced by the exact Among Us build being targeted.
"""

import argparse
import json
import re
import sys
from pathlib import Path

LANGUAGES = (
    "English", "Latam", "Brazilian", "Portuguese", "Korean", "Russian",
    "Dutch", "Filipino", "French", "German", "Italian", "Japanese",
    "Spanish", "SChinese", "TChinese", "Irish",
)
IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dump", type=Path, required=True,
                        help="StringNameUtils dumped_<language>.json file")
    parser.add_argument("--base-language", choices=LANGUAGES, default="English")
    parser.add_argument("--output", type=Path, required=True,
                        help="Normalized inventory JSON for the NWA generator")
    args = parser.parse_args()

    try:
        source = json.loads(args.dump.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: unable to read dump: {exc}")
        return 2

    if not isinstance(source, dict) or not source:
        print("ERROR: dump must be a non-empty JSON object.")
        return 2

    invalid = []
    normalized = {"Base Language": args.base_language}
    for name, value in source.items():
        if not isinstance(name, str) or not IDENTIFIER.fullmatch(name):
            invalid.append(f"invalid StringNames key: {name!r}")
        elif not isinstance(value, str):
            invalid.append(f"{name}: expected a string value")
        else:
            normalized[name] = value

    if invalid:
        print("ERROR: dump validation failed:")
        for item in invalid:
            print(" - " + item)
        return 2

    if len(normalized) == 1:
        print("ERROR: dump contains no usable StringNames entries.")
        return 2

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(normalized, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"OK: normalized {len(normalized) - 1} StringNames entries.")
    print("WARNING: this file is only an inventory; it does not prove target-build compatibility or Arabic RTL support.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
