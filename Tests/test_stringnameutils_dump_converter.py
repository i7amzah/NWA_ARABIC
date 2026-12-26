#!/usr/bin/env python3
"""Tests for StringNameUtils dump normalization."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONVERTER = ROOT / "Tools/convert_stringnameutils_dump.py"


class StringNameDumpConverterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.dump = self.root / "dumped_English.json"
        self.output = self.root / "inventory.json"

    def tearDown(self):
        self.temp.cleanup()

    def write_dump(self, data):
        self.dump.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def run_converter(self):
        return subprocess.run(
            [sys.executable, str(CONVERTER), "--dump", str(self.dump),
             "--base-language", "English", "--output", str(self.output)],
            capture_output=True, text=True, check=False,
        )

    def test_converts_valid_dump(self):
        self.write_dump({"PlayGame": "Play", "BackButton": "Back"})
        result = self.run_converter()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(
            json.loads(self.output.read_text(encoding="utf-8")),
            {"Base Language": "English", "PlayGame": "Play", "BackButton": "Back"},
        )

    def test_rejects_invalid_identifier(self):
        self.write_dump({"Play Game": "Play"})
        result = self.run_converter()
        self.assertEqual(result.returncode, 2)
        self.assertIn("invalid StringNames key", result.stdout)
        self.assertFalse(self.output.exists())

    def test_rejects_non_string_value(self):
        self.write_dump({"PlayGame": 42})
        result = self.run_converter()
        self.assertEqual(result.returncode, 2)
        self.assertIn("expected a string value", result.stdout)
        self.assertFalse(self.output.exists())

    def test_rejects_empty_dump(self):
        self.write_dump({})
        result = self.run_converter()
        self.assertEqual(result.returncode, 2)
        self.assertIn("non-empty JSON object", result.stdout)
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
