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
        self.provenance = self.root / "provenance.json"

    def tearDown(self):
        self.temp.cleanup()

    def write_dump(self, data):
        self.dump.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def run_converter(self, with_provenance=False):
        command = [sys.executable, str(CONVERTER), "--dump", str(self.dump),
                   "--base-language", "English", "--output", str(self.output)]
        if with_provenance:
            command.extend(["--provenance-output", str(self.provenance)])
        return subprocess.run(
            command,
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

    def test_writes_optional_provenance_sidecar_without_claiming_build_identity(self):
        import hashlib
        from datetime import datetime

        self.write_dump({"PlayGame": "Play", "BackButton": "Back"})
        raw_dump = self.dump.read_bytes()
        result = self.run_converter(with_provenance=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        metadata = json.loads(self.provenance.read_text(encoding="utf-8"))
        self.assertEqual(metadata["source_dump_filename"], self.dump.name)
        self.assertEqual(metadata["source_dump_sha256"], hashlib.sha256(raw_dump).hexdigest())
        self.assertEqual(metadata["base_language"], "English")
        self.assertIsNone(metadata["target"]["steam_app_id"])
        self.assertIsNone(metadata["target"]["steam_build_id"])
        datetime.fromisoformat(metadata["converted_at_utc"])

    def test_default_conversion_does_not_create_provenance_sidecar(self):
        self.write_dump({"PlayGame": "Play"})
        result = self.run_converter()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertFalse(self.provenance.exists())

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
