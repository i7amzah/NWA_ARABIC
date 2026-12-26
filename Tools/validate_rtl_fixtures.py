#!/usr/bin/env python3
"""Validate coverage and structure of the manual RTL visual-test fixtures.

This checks test data only. It does not shape Arabic or validate rendered output.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURE_PATH = ROOT / "Tests" / "rtl-visual-test-cases.json"
REQUIRED_IDS = {
    "arabic_joining", "arabic_sentence", "mixed_latin_code", "western_digits",
    "punctuation", "parentheses", "placeholder", "rich_text", "multiline",
    "input_field", "long_label", "fallback_glyphs",
}


def validate(data: object) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["fixture root must be a JSON object"]
    if data.get("schema_version") != 1:
        errors.append("schema_version must be 1")
    if not isinstance(data.get("purpose"), str) or "do not prove" not in data["purpose"]:
        errors.append("purpose must clearly state that fixtures do not prove rendering")
    target = data.get("target")
    if not isinstance(target, dict) or target.get("steam_app_id") != 945360 or target.get("steam_build_id") != 26576233:
        errors.append("target must identify Steam App ID 945360 and Build ID 26576233")
    cases = data.get("cases")
    if not isinstance(cases, list):
        return errors + ["cases must be an array"]
    seen: set[str] = set()
    for index, case in enumerate(cases):
        prefix = f"cases[{index}]"
        if not isinstance(case, dict):
            errors.append(f"{prefix} must be an object")
            continue
        case_id = case.get("id")
        if not isinstance(case_id, str) or not case_id:
            errors.append(f"{prefix}.id must be a non-empty string")
            continue
        if case_id in seen:
            errors.append(f"duplicate case id: {case_id}")
        seen.add(case_id)
        if not isinstance(case.get("category"), str) or not case["category"]:
            errors.append(f"{case_id}: category is required")
        if not isinstance(case.get("text"), str) or not case["text"]:
            errors.append(f"{case_id}: text is required")
        if not isinstance(case.get("checks"), list) or not case["checks"] or not all(isinstance(x, str) and x for x in case["checks"]):
            errors.append(f"{case_id}: checks must be a non-empty string array")
        if case_id == "multiline" and isinstance(case.get("text"), str) and "\\n" in case["text"]:
            errors.append("multiline: use an actual newline character, not a literal backslash-n sequence")
        if case_id == "multiline" and isinstance(case.get("text"), str) and "\n" not in case["text"]:
            errors.append("multiline: fixture must contain at least one actual newline")
    missing = REQUIRED_IDS - seen
    if missing:
        errors.append("missing required cases: " + ", ".join(sorted(missing)))
    note = data.get("execution_note")
    if not isinstance(note, str) or "human" not in note.lower() or "exact target game build" not in note:
        errors.append("execution_note must require human review on the exact target game build")
    return errors


def main() -> int:
    try:
        data = json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: cannot read RTL fixtures: {exc}")
        return 1
    errors = validate(data)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    print(f"OK: {len(data['cases'])} RTL visual-test fixtures are structurally complete.")
    print("NOTE: this does not validate Arabic shaping, bidi order, fonts, or game rendering.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
