#!/usr/bin/env python3
"""Tests for the StringNames call-site evidence template validator."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "Tools/validate_callsite_evidence.py"
DEFAULT = ROOT / "Localization/mappings/callsite-evidence.template.json"


class CallsiteEvidenceTemplateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "template.json"
        self.data = json.loads(DEFAULT.read_text(encoding="utf-8"))

    def tearDown(self):
        self.temp.cleanup()

    def run_tool(self):
        self.path.write_text(json.dumps(self.data, ensure_ascii=False), encoding="utf-8")
        return subprocess.run(
            [sys.executable, str(TOOL), "--template", str(self.path)],
            capture_output=True, text=True, check=False,
        )

    def test_template_is_valid_and_explicitly_unverified(self):
        result = subprocess.run([sys.executable, str(TOOL)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("contains no fabricated evidence", result.stdout)

    def test_rejects_unverified_provenance(self):
        self.data["provenance"]["english_dump_sha256"] = "a" * 64
        result = self.run_tool()
        self.assertEqual(result.returncode, 1)
        self.assertIn("unverified provenance", result.stdout)

    def test_rejects_changed_capture_method(self):
        self.data["provenance"]["capture_method"] = "guessed"
        result = self.run_tool()
        self.assertEqual(result.returncode, 1)
        self.assertIn("capture method must remain illustrative", result.stdout)

    def test_rejects_wrong_target_build(self):
        self.data["target"]["steam_build_id"] = "different"
        result = self.run_tool()
        self.assertEqual(result.returncode, 1)
        self.assertIn("target must be Steam App 945360 / Build 26576233", result.stdout)

    def test_rejects_fabricated_callsite_evidence_in_template(self):
        self.data["entries"][0]["callsite_evidence"] = "Some guessed method"
        result = self.run_tool()
        self.assertEqual(result.returncode, 1)
        self.assertIn("fabricated call-site evidence", result.stdout)

    def test_rejects_completed_review_on_example_entry(self):
        self.data["entries"][0]["review_status"] = "verified"
        result = self.run_tool()
        self.assertEqual(result.returncode, 1)
        self.assertIn("illustrative and pending", result.stdout)

    def test_rejects_missing_evidence_rules(self):
        self.data["accepted_callsite_evidence"] = [" "]
        result = self.run_tool()
        self.assertEqual(result.returncode, 1)
        self.assertIn("accepted evidence rules", result.stdout)


if __name__ == "__main__":
    unittest.main()
