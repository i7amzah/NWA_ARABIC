#!/usr/bin/env python3
"""Unit tests for semantic-to-StringNames mapping validation."""

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "Tools/validate_string_mapping.py"
SPEC = importlib.util.spec_from_file_location("validate_string_mapping", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class StringMappingValidationTests(unittest.TestCase):
    def setUp(self):
        self.ar = {"menu.play": "العب", "menu.back": "رجوع"}
        self.en = {"menu.play": "Play", "menu.back": "Back"}
        self.mapping = {
            "target": {"steam_app_id": 945360, "steam_build_id": "26576233"},
            "mappings": {
                "menu.play": {"game_string_name": "PlayLabel", "review_status": "verified"},
                "menu.back": {"game_string_name": None, "review_status": "unverified"},
            },
        }
        self.inventory = {
            "target": {"steam_app_id": 945360, "steam_build_id": "26576233"},
            "enum_fields": ["PlayLabel", "BackButton"],
            "count": 2,
        }

    def validate(self):
        return MODULE.validate(self.ar, self.en, self.mapping, self.inventory)

    def test_accepts_valid_partial_mapping(self):
        error, summary = self.validate()
        self.assertEqual(error, "")
        self.assertEqual(summary, {
            "total": 2, "verified": 1, "candidates": 0, "unverified": 1
        })

    def test_rejects_wrong_mapping_target(self):
        self.mapping["target"]["steam_build_id"] = "other"
        error, _ = self.validate()
        self.assertIn("mapping target must match", error)

    def test_rejects_wrong_inventory_target(self):
        self.inventory["target"]["steam_build_id"] = "other"
        error, _ = self.validate()
        self.assertIn("inventory target must explicitly match", error)

    def test_rejects_duplicate_inventory_identifiers(self):
        self.inventory["enum_fields"].append("PlayLabel")
        self.inventory["count"] = 3
        error, _ = self.validate()
        self.assertIn("inventory contains duplicate identifiers", error)

    def test_rejects_inventory_count_mismatch(self):
        self.inventory["count"] = 3
        error, _ = self.validate()
        self.assertIn("inventory count does not match", error)

    def test_rejects_missing_inventory_count(self):
        del self.inventory["count"]
        error, _ = self.validate()
        self.assertIn("inventory count does not match", error)

    def test_rejects_catalog_key_mismatch(self):
        self.en["menu.extra"] = "Extra"
        error, _ = self.validate()
        self.assertIn("key sets must match exactly", error)

    def test_rejects_duplicate_game_identifiers(self):
        self.mapping["mappings"]["menu.back"] = {
            "game_string_name": "PlayLabel", "review_status": "candidate"
        }
        error, _ = self.validate()
        self.assertIn("duplicate game identifier", error)

    def test_rejects_identifier_absent_from_inventory(self):
        self.mapping["mappings"]["menu.play"]["game_string_name"] = "MadeUp"
        error, _ = self.validate()
        self.assertIn("absent from the target-build inventory", error)

    def test_rejects_unknown_review_status(self):
        self.mapping["mappings"]["menu.play"]["review_status"] = "approved-ish"
        error, _ = self.validate()
        self.assertIn("must be marked verified or candidate", error)

    def test_rejects_null_mapping_not_marked_unverified(self):
        self.mapping["mappings"]["menu.back"]["review_status"] = "candidate"
        error, _ = self.validate()
        self.assertIn("null mapping must remain marked unverified", error)


if __name__ == "__main__":
    unittest.main()
