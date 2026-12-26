#!/usr/bin/env python3
"""Unit tests for translation placeholder and Unicode checks."""

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "Tools/validate_translation_text.py"
SPEC = importlib.util.spec_from_file_location("validate_translation_text", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class TranslationTextValidationTests(unittest.TestCase):
    def test_accepts_matching_named_and_printf_placeholders(self):
        errors, _ = MODULE.check_catalogs(
            {"one": "Hello {player}", "two": "Score: %d", "three": "Hi {{user_name}}"},
            {"one": "مرحباً {player}", "two": "النقاط: %d", "three": "أهلاً {{user_name}}"},
        )
        self.assertEqual(errors, [])

    def test_rejects_missing_or_changed_placeholder(self):
        errors, _ = MODULE.check_catalogs(
            {"one": "مرحباً"},
            {"one": "Hello {player}"},
        )
        self.assertEqual(len(errors), 1)
        self.assertIn("placeholder mismatch", errors[0])

    def test_rejects_different_key_sets(self):
        errors, _ = MODULE.check_catalogs({"one": "واحد"}, {"two": "Two"})
        self.assertEqual(errors, ["Arabic and English key sets differ."])

    def test_rejects_non_string_values(self):
        errors, _ = MODULE.check_catalogs({"one": 12}, {"one": "One"})
        self.assertIn("values must be strings", errors[0])

    def test_rejects_control_characters_but_allows_newline_and_tab(self):
        errors, _ = MODULE.check_catalogs(
            {"one": "سطر أول\nسطر ثان\tنهاية", "two": "نص\u0007ممنوع"},
            {"one": "Line one\nLine two\tEnd", "two": "Text"},
        )
        self.assertEqual(len(errors), 1)
        self.assertIn("control or surrogate", errors[0])

    def test_rejects_surrogate_characters(self):
        errors, _ = MODULE.check_catalogs(
            {"one": "نص\ud800"},
            {"one": "Text"},
        )
        self.assertEqual(len(errors), 1)
        self.assertIn("control or surrogate", errors[0])

    def test_non_arabic_notice_is_not_a_failure(self):
        errors, notices = MODULE.check_catalogs(
            {"one": "NWA 2026"},
            {"one": "NWA 2026"},
        )
        self.assertEqual(errors, [])
        self.assertEqual(len(notices), 1)
        self.assertIn("no Arabic-block character", notices[0])


if __name__ == "__main__":
    unittest.main()
