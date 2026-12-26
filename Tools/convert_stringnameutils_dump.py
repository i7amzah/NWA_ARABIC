#!/usr/bin/env python3
"""Normalize a StringNameUtils JSON dump for the NWA LanguageAdder pipeline.

This is an independent data converter; it does not include or depend on StringNameUtils.
Only use a dump produced by the exact Among Us build being targeted.
"""

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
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
    parser.add_argument("--provenance-output", type=Path,
                        help="Optional JSON sidecar recording source filename, SHA-256, language, and conversion time")
    args = parser.parse_args()

    try:
        raw_dump = args.dump.read_bytes()
        source = json.loads(raw_dump.decode("utf-8-sig"))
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
    if args.provenance_output:
        provenance = {
            "source_dump_filename": args.dump.name,
            "source_dump_sha256": hashlib.sha256(raw_dump).hexdigest(),
            "base_language": args.base_language,
            "converted_at_utc": datetime.now(timezone.utc).isoformat(),
            "target": {
                "steam_app_id": None,
                "steam_build_id": None,
                "note": "Not inferred by this converter; record independently verified target-build provenance separately."
            },
        }
        args.provenance_output.parent.mkdir(parents=True, exist_ok=True)
        args.provenance_output.write_text(
            json.dumps(provenance, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"OK: wrote provenance sidecar to {args.provenance_output}.")
    print(f"OK: normalized {len(normalized) - 1} StringNames entries.")
    print("WARNING: this file is only an inventory; it does not prove target-build compatibility or Arabic RTL support.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
