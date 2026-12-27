import tempfile
import unittest
from pathlib import Path

from Tools.validate_artwork import (
    EFFECT_MASTERS,
    EXPECTED_EFFECT_MASTERS,
    EXPECTED_MASTERS,
    MASTERS,
    validate_master_transparency,
)


class MasterTransparencyTests(unittest.TestCase):
    def validate(self, svg):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "master.svg"
            path.write_text(svg, encoding="utf-8")
            return validate_master_transparency(path)

    def test_all_repository_masters_are_vector_and_transparent(self):
        for name in sorted(EXPECTED_MASTERS):
            with self.subTest(master=name):
                self.assertEqual(validate_master_transparency(MASTERS / name), [])

    def test_all_repository_effect_masters_are_vector_and_transparent(self):
        for name in sorted(EXPECTED_EFFECT_MASTERS):
            with self.subTest(master=name):
                self.assertEqual(validate_master_transparency(EFFECT_MASTERS / name), [])

    def test_accepts_vector_master_without_background(self):
        self.assertEqual(
            self.validate('<svg xmlns="http://www.w3.org/2000/svg"><path d="M0 0"/></svg>'),
            [],
        )

    def test_rejects_opaque_full_canvas_background(self):
        errors = self.validate(
            '<svg xmlns="http://www.w3.org/2000/svg"><rect width="512" height="512" fill="#fff"/></svg>'
        )
        self.assertTrue(any("transparent export" in error for error in errors))

    def test_allows_explicitly_transparent_full_canvas_rect(self):
        self.assertEqual(
            self.validate(
                '<svg xmlns="http://www.w3.org/2000/svg"><rect width="512" height="512" fill="none"/></svg>'
            ),
            [],
        )

    def test_allows_full_canvas_rect_with_zero_opacity(self):
        self.assertEqual(
            self.validate(
                '<svg xmlns="http://www.w3.org/2000/svg"><rect width="512" height="512" fill="#fff" opacity="0"/></svg>'
            ),
            [],
        )

    def test_reports_invalid_rectangle_geometry_without_crashing(self):
        errors = self.validate(
            '<svg xmlns="http://www.w3.org/2000/svg"><rect width="not-a-number" height="512" fill="#fff"/></svg>'
        )
        self.assertTrue(any("must be numeric" in error for error in errors))

    def test_rejects_embedded_raster_images(self):
        errors = self.validate(
            '<svg xmlns="http://www.w3.org/2000/svg"><image href="data:image/png;base64,AAAA"/></svg>'
        )
        self.assertTrue(any("vector-only" in error for error in errors))

    def test_all_repository_effect_masters_use_vector_text_paths(self):
        for name in sorted(EXPECTED_EFFECT_MASTERS):
            with self.subTest(master=name):
                source = (EFFECT_MASTERS / name).read_text(encoding="utf-8")
                self.assertNotRegex(source, r"<text\\b")


if __name__ == "__main__":
    unittest.main()
