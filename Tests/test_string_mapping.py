#!/usr/bin/env python3
"""Unit tests for the safe LanguageAdder translation generator."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GENERATOR = ROOT / "Tools/build_languageadder_translation.py"


class TranslationGeneratorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.ar = self.root / "ar.json"
        self.en = self.root / "en.json"
        self.mapping = self.root / "mapping.json"
        self.inventory = self.root / "inventory.json"
        self.output = self.root / "out/Translation.json"

        self.write(self.ar, {"strings": {"menu.play": "العب", "menu.back": "رجوع"}})
        self.write(self.en, {"strings": {"menu.play": "Play", "menu.back": "Back"}})
        self.write(self.mapping, {
            "target": {"steam_app_id": 945360, "steam_build_id": "26576233"},
            "mappings": {
                "menu.play": {"game_string_name": "PlayGame", "review_status": "verified"},
                "menu.back": {"game_string_name": None, "review_status": "unverified"},
            }
        })
        self.write(self.inventory, {"Base Language": "English", "PlayGame": "Play"})

    def tearDown(self):
        self.temp.cleanup()

    @staticmethod
    def write(path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")

    def run_generator(self):
        return subprocess.run(
            [
                sys.executable, str(GENERATOR),
                "--arabic", str(self.ar),
                "--english", str(self.en),
                "--mapping", str(self.mapping),
                "--inventory", str(self.inventory),
                "--output", str(self.output),
            ],
            capture_output=True, text=True, check=False,
        )

    def test_generates_only_verified_inventory_keys(self):
        result = self.run_generator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        generated = json.loads(self.output.read_text(encoding="utf-8"))
        self.assertEqual(generated, {"Base Language": "English", "PlayGame": "العب"})
        self.assertIn("1 source keys remain unmapped", result.stdout)

    def test_generates_from_exact_target_build_metadata_inventory(self):
        self.write(self.inventory, {
            "target": {"steam_app_id": 945360, "steam_build_id": "26576233"},
            "enum_fields": ["PlayGame"],
            "count": 1,
        })
        result = self.run_generator()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        generated = json.loads(self.output.read_text(encoding="utf-8"))
        self.assertEqual(generated, {"Base Language": "English", "PlayGame": "العب"})
        self.assertIn("target-build metadata inventory", result.stdout)

    def test_rejects_metadata_inventory_for_different_build(self):
        self.write(self.inventory, {
            "target": {"steam_app_id": 945360, "steam_build_id": "other"},
            "enum_fields": ["PlayGame"],
        })
        result = self.run_generator()
        self.assertEqual(result.returncode, 2)
        self.assertIn("metadata inventory must explicitly match", result.stdout)
        self.assertFalse(self.output.exists())

    def test_rejects_identifier_missing_from_inventory(self):
        data = json.loads(self.mapping.read_text(encoding="utf-8"))
        data["mappings"]["menu.play"]["game_string_name"] = "InventedStringName"
        self.write(self.mapping, data)
        result = self.run_generator()
        self.assertEqual(result.returncode, 2)
        self.assertIn("absent from supplied target-build inventory", result.stdout)
        self.assertFalse(self.output.exists())


    def test_rejects_mapping_for_different_target_build(self):
        data = json.loads(self.mapping.read_text(encoding="utf-8"))
        data["target"]["steam_build_id"] = "different-build"
        self.write(self.mapping, data)
        result = self.run_generator()
        self.assertEqual(result.returncode, 2)
        self.assertIn("mapping target must explicitly match", result.stdout)
        self.assertFalse(self.output.exists())

    def test_rejects_populated_mapping_not_marked_verified(self):
        data = json.loads(self.mapping.read_text(encoding="utf-8"))
        data["mappings"]["menu.play"]["review_status"] = "unverified"
        self.write(self.mapping, data)
        result = self.run_generator()
        self.assertEqual(result.returncode, 2)
        self.assertIn("review_status='verified'", result.stdout)
        self.assertFalse(self.output.exists())

    def test_refuses_empty_verified_mapping(self):
        data = json.loads(self.mapping.read_text(encoding="utf-8"))
        data["mappings"]["menu.play"] = {"game_string_name": None, "review_status": "unverified"}
        self.write(self.mapping, data)
        result = self.run_generator()
        self.assertEqual(result.returncode, 2)
        self.assertIn("no verified mappings", result.stdout)
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
