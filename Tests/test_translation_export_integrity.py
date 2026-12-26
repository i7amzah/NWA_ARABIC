#!/usr/bin/env python3
"""Regression tests for translation export inventory integrity."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "Tools/build_languageadder_translation.py"


class TranslationExportIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.inventory = {
            "target": {"steam_app_id": 945360, "steam_build_id": "26576233"},
            "enum_fields": ["BackButton"], "count": 1,
        }
        self.mapping = {
            "target": self.inventory["target"].copy(),
            "mappings": {"menu.back": {
                "game_string_name": "BackButton", "review_status": "verified"
            }},
        }
        self.write("ar.json", {"strings": {"menu.back": "رجوع"}})
        self.write("en.json", {"strings": {"menu.back": "Back"}})

    def tearDown(self):
        self.temp.cleanup()

    def write(self, name, data):
        (self.root / name).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def run_tool(self):
        self.write("inventory.json", self.inventory)
        self.write("mapping.json", self.mapping)
        return subprocess.run([
            sys.executable, str(TOOL), "--inventory", str(self.root / "inventory.json"),
            "--mapping", str(self.root / "mapping.json"),
            "--arabic", str(self.root / "ar.json"), "--english", str(self.root / "en.json"),
            "--output", str(self.root / "out.json"),
        ], capture_output=True, text=True, check=False)

    def test_non_english_dump_rejected(self):
        self.inventory = {"Base Language": "French", "BackButton": "Retour"}
        result = self.run_tool()
        self.assertEqual(result.returncode, 2)
        self.assertIn("Base Language=English", result.stdout)
        self.assertFalse((self.root / "out.json").exists())

    def test_valid_export(self):
        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads((self.root / "out.json").read_text(encoding="utf-8"))["BackButton"], "رجوع")

    def test_duplicate_inventory_rejected(self):
        self.inventory["enum_fields"].append("BackButton")
        self.inventory["count"] = 2
        result = self.run_tool()
        self.assertEqual(result.returncode, 2)
        self.assertIn("duplicate identifiers", result.stdout)
        self.assertFalse((self.root / "out.json").exists())

    def test_count_mismatch_rejected(self):
        self.inventory["count"] = 2
        result = self.run_tool()
        self.assertEqual(result.returncode, 2)
        self.assertIn("count does not match", result.stdout)

    def test_null_mapping_requires_unverified_status(self):
        self.mapping["mappings"]["menu.back"]["game_string_name"] = None
        result = self.run_tool()
        self.assertEqual(result.returncode, 2)
        self.assertIn("null mapping must remain unverified", result.stdout)

    def test_empty_mapping_rejected(self):
        self.mapping["mappings"]["menu.back"]["game_string_name"] = ""
        result = self.run_tool()
        self.assertEqual(result.returncode, 2)
        self.assertIn("invalid empty or non-string mapping", result.stdout)


if __name__ == "__main__":
    unittest.main()
