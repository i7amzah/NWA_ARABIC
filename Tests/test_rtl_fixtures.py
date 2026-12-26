import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "Tools" / "validate_rtl_fixtures.py"
SPEC = importlib.util.spec_from_file_location("validate_rtl_fixtures", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(MODULE)


class RtlFixtureTests(unittest.TestCase):
    def setUp(self):
        import json
        self.data = json.loads((ROOT / "Tests" / "rtl-visual-test-cases.json").read_text(encoding="utf-8"))

    def test_repository_fixture_set_is_valid(self):
        self.assertEqual(MODULE.validate(self.data), [])

    def test_missing_mixed_direction_case_is_rejected(self):
        self.data["cases"] = [case for case in self.data["cases"] if case["id"] != "mixed_latin_code"]
        self.assertTrue(any("missing required cases" in error for error in MODULE.validate(self.data)))

    def test_duplicate_case_id_is_rejected(self):
        self.data["cases"].append(dict(self.data["cases"][0]))
        self.assertTrue(any("duplicate case id" in error for error in MODULE.validate(self.data)))

    def test_multiline_fixture_uses_real_newline(self):
        case = next(case for case in self.data["cases"] if case["id"] == "multiline")
        self.assertIn("\\n", case["text"])
        self.assertNotIn("\\\\n", case["text"])

    def test_fixture_does_not_claim_runtime_validation(self):
        self.data["purpose"] = "These fixtures prove rendering."
        self.assertTrue(any("purpose must clearly state" in error for error in MODULE.validate(self.data)))


if __name__ == "__main__":
    unittest.main()
