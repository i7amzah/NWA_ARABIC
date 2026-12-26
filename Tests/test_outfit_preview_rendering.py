import struct
import tempfile
import unittest
from pathlib import Path

from Tools.render_outfit_previews import (
    OUTFITS,
    PNG_SIGNATURE,
    PREVIEW_SIZE,
    render_previews,
)


def write_png_header(path: str, width: int = PREVIEW_SIZE, height: int = PREVIEW_SIZE):
    # A header fixture is sufficient for exercising the renderer's signature/IHDR gate.
    header = (
        PNG_SIGNATURE
        + struct.pack(">I", 13)
        + b"IHDR"
        + struct.pack(">II", width, height)
    )
    Path(path).write_bytes(header)


class OutfitPreviewRenderingTests(unittest.TestCase):
    def test_renders_exactly_four_presentation_previews(self):
        calls = []

        def fake_renderer(**kwargs):
            calls.append(kwargs)
            write_png_header(kwargs["write_to"])

        with tempfile.TemporaryDirectory() as tmp:
            outputs = render_previews(Path(tmp), renderer=fake_renderer)
            self.assertEqual(len(outputs), 4)
            self.assertEqual([p.name for p in outputs], [
                f"{outfit_id}-preview.png" for outfit_id, _ in OUTFITS
            ])
            self.assertEqual(len(calls), 4)
            self.assertTrue(all(c["output_width"] == PREVIEW_SIZE for c in calls))
            self.assertTrue(all(c["output_height"] == PREVIEW_SIZE for c in calls))
            self.assertTrue(all(Path(c["url"]).is_file() for c in calls))

    def test_rejects_non_png_renderer_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            def fake_renderer(**kwargs):
                Path(kwargs["write_to"]).write_bytes(b"not a png")

            with self.assertRaisesRegex(RuntimeError, "valid PNG header"):
                render_previews(Path(tmp), renderer=fake_renderer)

    def test_rejects_wrong_preview_dimensions(self):
        with tempfile.TemporaryDirectory() as tmp:
            def fake_renderer(**kwargs):
                write_png_header(kwargs["write_to"], width=512, height=512)

            with self.assertRaisesRegex(RuntimeError, "unexpected dimensions"):
                render_previews(Path(tmp), renderer=fake_renderer)

    def test_preview_renderer_does_not_write_into_game_export_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            output_dir = Path(tmp) / "review-artifacts"
            render_previews(output_dir, renderer=lambda **kwargs: write_png_header(kwargs["write_to"]))
            self.assertFalse((Path(tmp) / "Artwork" / "Exports").exists())


if __ (name__ == "__main__"):
    unittest.main()
