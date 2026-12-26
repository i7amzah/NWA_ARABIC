import importlib.util
import struct
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "Tools" / "validate_cosmetic_exports.py"
SPEC = importlib.util.spec_from_file_location("validate_cosmetic_exports", MODULE_PATH)
VALIDATOR = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(VALIDATOR)


def png_header(width: int, height: int, color_type: int) -> bytes:
    # The validator intentionally reads only the PNG signature and IHDR fields.
    return (
        VALIDATOR.PNG_SIGNATURE
        + struct.pack(">I", 13)
        + b"IHDR"
        + struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, 0)
    )


class CosmeticExportValidationTests(unittest.TestCase):
    def test_current_manifest_is_valid_and_exports_remain_unexported(self):
        self.assertEqual(VALIDATOR.validate(), [])

    def test_each_outfit_maps_to_an_existing_visual_master_and_unique_export_path(self):
        import json
        manifest_path = Path(__file__).resolve().parents[1] / "Artwork" / "Exports" / "export-manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        source_paths = []
        export_paths = []
        for outfit in manifest["outfits"]:
            source = Path(__file__).resolve().parents[1] / outfit["source_svg"]
            self.assertTrue(source.is_file(), outfit["source_svg"])
            source_paths.append(outfit["source_svg"])
            export_paths.append(outfit["planned_export_path"])
        self.assertEqual(len(source_paths), len(set(source_paths)))
        self.assertEqual(len(export_paths), len(set(export_paths)))

    def test_rgba_png_dimensions_and_alpha_are_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "rgba.png"
            path.write_bytes(png_header(128, 256, 6))
            self.assertEqual(VALIDATOR.png_info(path), (128, 256, 1))

    def test_rgb_png_is_detected_as_without_alpha(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "rgb.png"
            path.write_bytes(png_header(64, 96, 2))
            self.assertEqual(VALIDATOR.png_info(path), (64, 96, 0))

    def test_invalid_png_signature_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.png"
            path.write_bytes(b"not a png")
            with self.assertRaises(ValueError):
                VALIDATOR.png_info(path)


if __name__ == "__main__":
    unittest.main()
