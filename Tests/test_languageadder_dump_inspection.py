#!/usr/bin/env python3
"""Tests for LanguageAdder English dump inspection."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "Tools/inspect_languageadder_dump.py"


class LanguageAdderDumpInspectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.inventory = self.root / "Translation.json"
        self.english = self.root / "en.json"
        self.mapping = self.root / "mapping.json"
        self.output = self.root / "report.json"
        self.write(self.english, {"strings": {"menu.play": "Play", "menu.back": "Back"}})
        self.write(self.mapping, {"mappings": {
            "menu.play": {"game_string_name": "PlayGame", "review_status": "candidate"},
            "menu.back": {"game_string_name": "BackButton", "review_status": "verified"},
        }})
        self.write(self.inventory, {"Base Language": "English", "PlayGame": "Play", "BackButton": "Return"})

    def tearDown(self):
        self.temp.cleanup()

    @staticmethod
    def write(path, data):
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def run_tool(self, build="26576233"):
        return subprocess.run([
            sys.executable, str(TOOL), "--inventory", str(self.inventory),
            "--target-build-id", build, "--english", str(self.english),
            "--mapping", str(self.mapping), "--output", str(self.output),
        ], capture_output=True, text=True, check=False)

    def test_reports_text_matches_without_promoting_candidates(self):
        result = self.run_tool()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = json.loads(self.output.read_text(encoding="utf-8"))
        self.assertEqual(report["counts"]["candidate_text_match_callsite_pending"], 1)
        self.assertEqual(report["counts"]["verified_text_mismatch"], 1)
        self.assertFalse(report["entries"][0]["promoted_automatically"])
        self.assertEqual(report["entries"][0]["existing_review_status"], "candidate")

    def test_rejects_unconfirmed_target_build(self):
        result = self.run_tool("different")
        self.assertEqual(result.returncode, 2)
        self.assertIn("target build must be explicitly confirmed", result.stdout)
        self.assertFalse(self.output.exists())

    def test_rejects_non_english_dump(self):
        self.write(self.inventory, {"Base Language": "French", "PlayGame": "Jouer"})
        result = self.run_tool()
        self.assertEqual(result.returncode, 2)
        self.assertIn("Base Language=English", result.stdout)
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
