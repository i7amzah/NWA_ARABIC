import tempfile
import unittest
from pathlib import Path

from Tools.render_outfit_previews import OUTFITS, PREVIEW_SIZE, render_previews


class OutfitPreviewRenderingTests(unittest.TestCase):
    def test_renders_exactly_four_presentation_previews(self):
        calls = []

        def fake_renderer(**kwargs):
            calls.append(kwargs)
            Path(kwargs["write_to"]).write_bytes(b"preview")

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

    def test_preview_renderer_does_not_write_into_game_export_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            output_dir = Path(tmp) / "review-artifacts"
            render_previews(output_dir, renderer=lambda **kwargs: Path(kwargs["write_to"]).write_bytes(b"x"))
            self.assertFalse((Path(tmp) / "Artwork" / "Exports").exists())


if __name__ == "__main__":
    unittest.main()
