"""Unit tests for the provisional cap PNG header checker."""
import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Tests"))
from check_hat_exports import CAPS, VIEWS, inspect_png, main


def png_header(width=300, height=375, depth=8, color=6,
               compression=0, filtering=0, interlace=0):
    return (b"\\x89PNG\\r\\n\\x1a\\n" + struct.pack(
        ">I", 13) + b"IHDR" + struct.pack(
        ">IIBBBBB", width, height, depth, color,
        compression, filtering, interlace) + b"\\x00\\x00\\x00\\x00")


class HatExportCheckerTests(unittest.TestCase):
    def test_accepts_rgba_and_grayscale_alpha_headers(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "hat.png"
            for color in (4, 6):
                path.write_bytes(png_header(color=color))
                self.assertEqual(inspect_png(path), (300, 375, 8))

    def test_rejects_rgb_without_alpha(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "hat.png"
            path.write_bytes(png_header(color=2))
            with self.assertRaisesRegex(ValueError, "expected grayscale-alpha"):
                inspect_png(path)

    def test_rejects_invalid_bit_depth_and_encoding(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "hat.png"
            path.write_bytes(png_header(depth=4, color=6))
            with self.assertRaisesRegex(ValueError, "bit depth"):
                inspect_png(path)
            path.write_bytes(png_header(interlace=2))
            with self.assertRaisesRegex(ValueError, "IHDR"):
                inspect_png(path)

    def test_rejects_zero_dimensions_and_bad_signature(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "hat.png"
            path.write_bytes(png_header(width=0))
            with self.assertRaisesRegex(ValueError, "dimensions"):
                inspect_png(path)
            path.write_bytes(b"not a png")
            with self.assertRaisesRegex(ValueError, "valid IHDR"):
                inspect_png(path)

    def test_full_export_set_is_checked(self):
        with tempfile.TemporaryDirectory() as folder:
            directory = Path(folder)
            for cap in CAPS:
                for view in VIEWS:
                    (directory / f"{cap}.{view}.png").write_bytes(png_header())
            self.assertEqual(main_with_directory(directory), 0)


def main_with_directory(directory):
    # Exercise the exact file naming contract without altering process arguments.
    errors = []
    for cap in CAPS:
        for view in VIEWS:
            path = directory / f"{cap}.{view}.png"
            try:
                inspect_png(path)
            except (OSError, ValueError) as exc:
                errors.append((path.name, str(exc)))
    return 1 if errors else 0


if __name__ == "__main__":
    unittest.main()
