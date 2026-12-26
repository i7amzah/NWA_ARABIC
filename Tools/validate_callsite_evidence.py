#!/usr/bin/env python3
"""Validate the call-site evidence template without treating it as real evidence."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "Localization/mappings/callsite-evidence.template.json"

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


def main():
    try:
        data = json.loads(TEMPLATE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: unable to read evidence template: {exc}")
        return 1

    target = data.get("target")
    if not isinstance(target, dict) or target.get("steam_app_id") != 945360 or str(target.get("steam_build_id")) != "26576233":
        print("ERROR: evidence template target must be Steam App 945360 / Build 26576233.")
        return 1

    provenance = data.get("provenance")
    if not isinstance(provenance, dict) or set(provenance) != REQUIRED_PROVENANCE:
        print("ERROR: evidence template provenance fields are incomplete or unexpected.")
        return 1
    if provenance.get("languageadder_version") != "1.4.4":
        print("ERROR: expected the reviewed LanguageAdder version 1.4.4.")
        return 1

    entries = data.get("entries")
    if not isinstance(entries, list) or len(entries) != 1 or not isinstance(entries[0], dict):
        print("ERROR: template must contain exactly one illustrative entry.")
        return 1
    entry = entries[0]
    if set(entry) != REQUIRED_ENTRY:
        print("ERROR: illustrative entry fields are incomplete or unexpected.")
        return 1
    if entry.get("semantic_id") != "example.semantic.id" or entry.get("review_status") != "pending":
        print("ERROR: example entry must remain explicitly illustrative and pending.")
        return 1
    if any(entry.get(field) is not None for field in (
        "ui_context", "screen_name", "callsite_type", "callsite_evidence",
        "reviewer_notes",
    )):
        print("ERROR: template must not contain fabricated call-site evidence.")
        return 1
    if entry.get("placeholder_review") != "pending" or entry.get("semantic_review") != "pending":
        print("ERROR: example reviews must remain pending.")
        return 1

    accepted = data.get("accepted_callsite_evidence")
    rejected = data.get("rejected_as_sufficient_evidence_alone")
    if not isinstance(accepted, list) or len(accepted) < 2 or not isinstance(rejected, list) or len(rejected) < 2:
        print("ERROR: evidence acceptance and rejection rules must be documented.")
        return 1

    print("OK: call-site evidence template is structurally valid and contains no fabricated evidence.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
