#!/usr/bin/env python3
"""Validate a StringNames call-site evidence template without inventing evidence."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TEMPLATE = ROOT / "Localization/mappings/callsite-evidence.template.json"

REQUIRED_PROVENANCE = {
    "game_version_label", "steam_depot_manifest_id", "languageadder_version",
    "english_dump_filename", "english_dump_sha256", "capture_method",
    "captured_at_utc", "reviewer_confirmation",
}
REQUIRED_ENTRY = {
    "semantic_id", "game_string_name", "observed_english", "source_text_match",
    "ui_context", "screen_name", "callsite_type", "callsite_evidence",
    "placeholder_review", "semantic_review", "review_status", "reviewer_notes",
}


def validate(data):
    if not isinstance(data, dict):
        return "top-level JSON value must be an object"

    target = data.get("target")
    if (not isinstance(target, dict) or target.get("steam_app_id") != 945360
            or str(target.get("steam_build_id")) != "26576233"):
        return "evidence template target must be Steam App 945360 / Build 26576233"

    provenance = data.get("provenance")
    if not isinstance(provenance, dict) or set(provenance) != REQUIRED_PROVENANCE:
        return "evidence template provenance fields are incomplete or unexpected"
    if provenance.get("languageadder_version") != "1.4.4":
        return "expected the reviewed LanguageAdder version 1.4.4"

    # The template is illustrative, not a captured evidence record.
    for field in ("game_version_label", "steam_depot_manifest_id",
                  "english_dump_filename", "english_dump_sha256",
                  "captured_at_utc", "reviewer_confirmation"):
        if provenance.get(field) is not None:
            return "template must not contain unverified provenance"
    if provenance.get("capture_method") != "LanguageAdder F1 example dump":
        return "template capture method must remain illustrative"

    entries = data.get("entries")
    if not isinstance(entries, list) or len(entries) != 1 or not isinstance(entries[0], dict):
        return "template must contain exactly one illustrative entry"
    entry = entries[0]
    if set(entry) != REQUIRED_ENTRY:
        return "illustrative entry fields are incomplete or unexpected"
    if entry.get("semantic_id") != "example.semantic.id" or entry.get("review_status") != "pending":
        return "example entry must remain explicitly illustrative and pending"
    if any(entry.get(field) is not None for field in (
        "ui_context", "screen_name", "callsite_type", "callsite_evidence",
        "reviewer_notes",
    )):
        return "template must not contain fabricated call-site evidence"
    if entry.get("placeholder_review") != "pending" or entry.get("semantic_review") != "pending":
        return "example reviews must remain pending"

    accepted = data.get("accepted_callsite_evidence")
    rejected = data.get("rejected_as_sufficient_evidence_alone")
    if (not isinstance(accepted, list) or len(accepted) < 2
            or not all(isinstance(item, str) and item.strip() for item in accepted)):
        return "accepted evidence rules must contain at least two non-empty descriptions"
    if (not isinstance(rejected, list) or len(rejected) < 2
            or not all(isinstance(item, str) and item.strip() for item in rejected)):
        return "rejected evidence rules must contain at least two non-empty descriptions"
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template", type=Path, default=DEFAULT_TEMPLATE,
                        help="Evidence template JSON (defaults to the repository template)")
    args = parser.parse_args()

    try:
        data = json.loads(args.template.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: unable to read evidence template: {exc}")
        return 1

    error = validate(data)
    if error:
        print(f"ERROR: {error}.")
        return 1

    print("OK: call-site evidence template is structurally valid and contains no fabricated evidence.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
