import struct
import tempfile
import unittest
import zlib
from pathlib import Path

from Tools.render_outfit_previews import (
    OUTFITS,
    PNG_SIGNATURE,
    PREVIEW_SIZE,
    render_previews,
    validate_preview_png,
)


def png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    body = chunk_type + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def write_valid_png(path: str, width: int = PREVIEW_SIZE, height: int = PREVIEW_SIZE):
    # A valid RGBA PNG with compressed transparent scanlines.
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    scanline = b"\x00" + (b"\x00" * width * 4)
    image_data = zlib.compress(scanline * height)
    Path(path).write_bytes(
        PNG_SIGNATURE
        + png_chunk(b"IHDR", ihdr)
        + png_chunk(b"IDAT", image_data)
        + png_chunk(b"IEND", b"")
    )


class OutfitPreviewRenderingTests(unittest.TestCase):
    def test_renders_exactly_four_presentation_previews(self):
        calls = []

        def fake_renderer(**kwargs):
            calls.append(kwargs)
            write_valid_png(kwargs["write_to"])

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
            path = Path(tmp) / "invalid.png"
            path.write_bytes(b"not a png")
            with self.assertRaisesRegex(RuntimeError, "valid PNG"):
                validate_preview_png(path)

    def test_rejects_truncated_png_without_iend(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "truncated.png"
            write_valid_png(str(path))
            path.write_bytes(path.read_bytes()[:-12])
            with self.assertRaisesRegex(RuntimeError, "incomplete"):
                validate_preview_png(path)

    def test_rejects_corrupt_chunk_checksum(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "corrupt.png"
            write_valid_png(str(path))
            data = bytearray(path.read_bytes())
            data[-5] ^= 0x01
            path.write_bytes(data)
            with self.assertRaisesRegex(RuntimeError, "checksum"):
                validate_preview_png(path)

    def test_rejects_corrupt_compressed_image_data_with_valid_chunk_checksum(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "invalid-image-data.png"
            ihdr = struct.pack(">IIBBBBB", PREVIEW_SIZE, PREVIEW_SIZE, 8, 6, 0, 0, 0)
            path.write_bytes(
                PNG_SIGNATURE
                + png_chunk(b"IHDR", ihdr)
                + png_chunk(b"IDAT", b"not-zlib-data")
                + png_chunk(b"IEND", b"")
            )
            with self.assertRaisesRegex(RuntimeError, "cannot be decompressed"):
                validate_preview_png(path)

    def test_rejects_nonconsecutive_idat_chunks(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "split-idat.png"
            ihdr = struct.pack(">IIBBBBB", PREVIEW_SIZE, PREVIEW_SIZE, 8, 6, 0, 0, 0)
            compressed = zlib.compress(b"\\x00" + (b"\\x00" * PREVIEW_SIZE * 4) * PREVIEW_SIZE)
            split = len(compressed) // 2
            path.write_bytes(
                PNG_SIGNATURE
                + png_chunk(b"IHDR", ihdr)
                + png_chunk(b"IDAT", compressed[:split])
                + png_chunk(b"tEXt", b"note\\x00between IDAT chunks")
                + png_chunk(b"IDAT", compressed[split:])
                + png_chunk(b"IEND", b"")
            )
            with self.assertRaisesRegex(RuntimeError, "must be consecutive"):
                validate_preview_png(path)

    def test_rejects_trailing_bytes_after_zlib_stream(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "trailing-zlib-data.png"
            ihdr = struct.pack(">IIBBBBB", PREVIEW_SIZE, PREVIEW_SIZE, 8, 6, 0, 0, 0)
            scanline = b"\\x00" + (b"\\x00" * PREVIEW_SIZE * 4)
            compressed = zlib.compress(scanline * PREVIEW_SIZE) + b"unexpected"
            path.write_bytes(
                PNG_SIGNATURE
                + png_chunk(b"IHDR", ihdr)
                + png_chunk(b"IDAT", compressed)
                + png_chunk(b"IEND", b"")
            )
            with self.assertRaisesRegex(RuntimeError, "trailing zlib stream"):
                validate_preview_png(path)

    def test_rejects_invalid_scanline_filter_byte(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "invalid-filter.png"
            ihdr = struct.pack(">IIBBBBB", PREVIEW_SIZE, PREVIEW_SIZE, 8, 6, 0, 0, 0)
            scanline = b"\\x05" + (b"\\x00" * PREVIEW_SIZE * 4)
            path.write_bytes(
                PNG_SIGNATURE
                + png_chunk(b"IHDR", ihdr)
                + png_chunk(b"IDAT", zlib.compress(scanline * PREVIEW_SIZE))
                + png_chunk(b"IEND", b"")
            )
            with self.assertRaisesRegex(RuntimeError, "invalid scanline filter"):
                validate_preview_png(path)

    def test_rejects_decoded_image_with_wrong_scanline_length(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "wrong-scanline-size.png"
            ihdr = struct.pack(">IIBBBBB", PREVIEW_SIZE, PREVIEW_SIZE, 8, 6, 0, 0, 0)
            # Valid zlib stream, but one byte shorter than the required RGBA row.
            malformed = b"\\x00" + (b"\\x00" * (PREVIEW_SIZE * 4 - 1))
            path.write_bytes(
                PNG_SIGNATURE
                + png_chunk(b"IHDR", ihdr)
                + png_chunk(b"IDAT", zlib.compress(malformed * PREVIEW_SIZE))
                + png_chunk(b"IEND", b"")
            )
            with self.assertRaisesRegex(RuntimeError, "unexpected decoded size"):
                validate_preview_png(path)

    def test_rejects_wrong_preview_dimensions(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "wrong-size.png"
            write_valid_png(str(path), width=512, height=512)
            with self.assertRaisesRegex(RuntimeError, "unexpected dimensions"):
                validate_preview_png(path)

    def test_preview_renderer_does_not_write_into_game_export_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            output_dir = Path(tmp) / "review-artifacts"
            render_previews(
                output_dir,
                renderer=lambda **kwargs: write_valid_png(kwargs["write_to"]),
            )
            self.assertFalse((Path(tmp) / "Artwork" / "Exports").exists())


if __name__ == "__main__":
    unittest.main()
