#!/usr/bin/env python3
"""Tests for the call-site evidence template validation contract."""

import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / "Tools/validate_callsite_evidence.py"


class CallsiteEvidenceTemplateTests(unittest.TestCase):
    def test_template_is_valid_and_explicitly_unverified(self):
        result = subprocess.run([sys.executable, str(TOOL)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("contains no fabricated evidence", result.stdout)


if __name__ == "__main__":
    unittest.main()
