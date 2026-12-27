import importlib.util
import hashlib
import json
import shutil
import struct
import tempfile
import unittest
import zlib
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parents[1] / "Tools" / "validate_cosmetic_exports.py"
SPEC = importlib.util.spec_from_file_location("validate_cosmetic_exports", MODULE_PATH)
VALIDATOR = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(VALIDATOR)


def png_chunk(kind: bytes, payload: bytes) -> bytes:
    checksum = zlib.crc32(kind + payload) & 0xFFFFFFFF
    return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", checksum)


def make_png(width: int, height: int, color_type: int, *, palette_alpha: bytes | None = None, alpha: int = 0) -> bytes:
    channels = {2: 3, 3: 1, 6: 4}[color_type]
    ihdr = struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, 0)
    chunks = [png_chunk(b"IHDR", ihdr)]
    if color_type == 3:
        palette_entries = max(1, len(palette_alpha or b""))
        chunks.append(png_chunk(b"PLTE", b"\x00\x00\x00" * palette_entries))
        if palette_alpha is not None:
            chunks.append(png_chunk(b"tRNS", palette_alpha))
    pixel = b"\x00\x00\x00" + bytes([alpha]) if color_type == 6 else bytes(channels)
    raw = (b"\x00" + pixel * width) * height
    chunks.append(png_chunk(b"IDAT", zlib.compress(raw)))
    chunks.append(png_chunk(b"IEND", b""))
    return VALIDATOR.PNG_SIGNATURE + b"".join(chunks)


class CosmeticExportValidationTests(unittest.TestCase):
    def test_current_manifest_is_valid_and_exports_remain_unexported(self):
        self.assertEqual(VALIDATOR.validate(), [])

    def test_exported_outfit_rejects_png_with_no_visible_pixels(self):
        from unittest.mock import patch

        source_root = Path(__file__).resolve().parents[1]
        manifest = json.loads((source_root / "Artwork/Exports/export-manifest.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as directory:
            temporary_root = Path(directory)
            for item in manifest["outfits"]:
                source = source_root / item["source_svg"]
                destination = temporary_root / item["source_svg"]
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, destination)
            for hat in manifest["headwear"]:
                source = source_root / hat["source_svg"]
                destination = temporary_root / hat["source_svg"]
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, destination)

            outfit = manifest["outfits"][0]
            outfit["status"] = "exported_pending_review"
            outfit["file"] = outfit["planned_export_path"]
            outfit["width"] = 2
            outfit["height"] = 2
            export_path = temporary_root / outfit["file"]
            export_path.parent.mkdir(parents=True, exist_ok=True)
            export_path.write_bytes(b"test-png-placeholder")
            outfit["sha256"] = hashlib.sha256(export_path.read_bytes()).hexdigest()

            manifest_path = temporary_root / "export-manifest.json"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            with patch.object(VALIDATOR, "ROOT", temporary_root), \
                 patch.object(VALIDATOR, "MANIFEST", manifest_path), \
                 patch.object(VALIDATOR, "png_info", return_value=(2, 2, 1, 1, 0)):
                errors = VALIDATOR.validate()

        self.assertTrue(any("NWA_OUTFIT_001: PNG contains no visible pixels" in error for error in errors))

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

    def test_export_file_must_match_its_planned_manifest_path(self):
        import copy
        import json
        from unittest.mock import patch

        manifest_path = Path(__file__).resolve().parents[1] / "Artwork" / "Exports" / "export-manifest.json"
        manifest = copy.deepcopy(json.loads(manifest_path.read_text(encoding="utf-8")))
        manifest["outfits"][0]["status"] = "exported_pending_review"
        manifest["outfits"][0]["file"] = "Artwork/Exports/Outfits/alternate.png"

        with tempfile.TemporaryDirectory() as directory:
            temporary_manifest = Path(directory) / "export-manifest.json"
            temporary_manifest.write_text(json.dumps(manifest), encoding="utf-8")
            with patch.object(VALIDATOR, "MANIFEST", temporary_manifest):
                errors = VALIDATOR.validate()
        self.assertTrue(any("must match its planned_export_path" in error for error in errors))

    def test_complete_rgba_png_dimensions_and_alpha_are_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "rgba.png"
            path.write_bytes(make_png(8, 6, 6))
            self.assertEqual(VALIDATOR.png_info(path), (8, 6, 1, 1, 0))

    def test_rgb_png_is_detected_as_without_alpha(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "rgb.png"
            path.write_bytes(make_png(4, 3, 2))
            self.assertEqual(VALIDATOR.png_info(path), (4, 3, 0, 0, 1))

    def test_palette_png_with_transparency_is_detected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "palette.png"
            path.write_bytes(make_png(2, 2, 3, palette_alpha=b"\x80"))
            self.assertEqual(VALIDATOR.png_info(path), (2, 2, 1, 1, 1))

    def test_transparent_pixels_are_detected_after_each_png_filter(self):
        with tempfile.TemporaryDirectory() as directory:
            ihdr = struct.pack(">IIBBBBB", 2, 2, 8, 6, 0, 0, 0)
            previous = bytes(8)
            current = b"\x00\x00\x00\xff\x00\x00\x00\x00"
            for filter_type in range(5):
                encoded = bytearray()
                for index, value in enumerate(current):
                    left = current[index - 4] if index >= 4 else 0
                    up = previous[index]
                    upper_left = previous[index - 4] if index >= 4 else 0
                    if filter_type == 0:
                        predictor = 0
                    elif filter_type == 1:
                        predictor = left
                    elif filter_type == 2:
                        predictor = up
                    elif filter_type == 3:
                        predictor = (left + up) // 2
                    else:
                        estimate = left + up - upper_left
                        distances = (abs(estimate - left), abs(estimate - up), abs(estimate - upper_left))
                        predictor = (left, up, upper_left)[distances.index(min(distances))]
                    encoded.append((value - predictor) & 0xFF)
                raw = b"\x00" + previous + bytes([filter_type]) + bytes(encoded)
                content = (
                    VALIDATOR.PNG_SIGNATURE
                    + png_chunk(b"IHDR", ihdr)
                    + png_chunk(b"IDAT", zlib.compress(raw))
                    + png_chunk(b"IEND", b"")
                )
                path = Path(directory) / f"filter-{filter_type}.png"
                path.write_bytes(content)
                with self.subTest(filter_type=filter_type):
                    self.assertEqual(VALIDATOR.png_info(path), (2, 2, 1, 1, 1))

    def test_fully_transparent_rgba_png_is_not_a_visible_export(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invisible.png"
            path.write_bytes(make_png(2, 2, 6, alpha=0))
            self.assertEqual(VALIDATOR.png_info(path), (2, 2, 1, 1, 0))

    def test_opaque_rgba_png_has_alpha_channel_but_no_transparent_pixels(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "opaque-rgba.png"
            path.write_bytes(make_png(2, 2, 6, alpha=255))
            self.assertEqual(VALIDATOR.png_info(path), (2, 2, 1, 0, 1))

    def test_palette_transparency_table_must_be_used_by_a_pixel(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "unused-palette-alpha.png"
            path.write_bytes(make_png(2, 2, 3, palette_alpha=b"\xff\x80"))
            self.assertEqual(VALIDATOR.png_info(path), (2, 2, 1, 0, 1))

    def test_truncated_header_and_missing_iend_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "truncated.png"
            path.write_bytes(VALIDATOR.PNG_SIGNATURE + png_chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0)))
            with self.assertRaises(ValueError):
                VALIDATOR.png_info(path)

    def test_corrupt_chunk_crc_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad-crc.png"
            content = bytearray(make_png(1, 1, 6))
            content[29] ^= 0x01
            path.write_bytes(content)
            with self.assertRaisesRegex(ValueError, "CRC mismatch"):
                VALIDATOR.png_info(path)

    def test_invalid_bit_depth_and_color_type_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad-depth.png"
            ihdr = struct.pack(">IIBBBBB", 1, 1, 3, 6, 0, 0, 0)
            path.write_bytes(VALIDATOR.PNG_SIGNATURE + png_chunk(b"IHDR", ihdr))
            with self.assertRaisesRegex(ValueError, "bit depth"):
                VALIDATOR.png_info(path)

    def test_invalid_compressed_image_data_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad-deflate.png"
            ihdr = struct.pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0)
            content = (
                VALIDATOR.PNG_SIGNATURE
                + png_chunk(b"IHDR", ihdr)
                + png_chunk(b"IDAT", b"not-deflate-data")
                + png_chunk(b"IEND", b"")
            )
            path.write_bytes(content)
            with self.assertRaisesRegex(ValueError, "zlib stream"):
                VALIDATOR.png_info(path)

    def test_decoded_pixel_data_must_match_ihdr_dimensions(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "short-scanline.png"
            ihdr = struct.pack(">IIBBBBB", 2, 2, 8, 6, 0, 0, 0)
            # One pixel row is not enough data for a 2x2 RGBA image.
            content = (
                VALIDATOR.PNG_SIGNATURE
                + png_chunk(b"IHDR", ihdr)
                + png_chunk(b"IDAT", zlib.compress(b"\x00\x00\x00\x00\x00"))
                + png_chunk(b"IEND", b"")
            )
            path.write_bytes(content)
            with self.assertRaisesRegex(ValueError, "length does not match"):
                VALIDATOR.png_info(path)

    def test_invalid_scanline_filter_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad-filter.png"
            ihdr = struct.pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0)
            content = (
                VALIDATOR.PNG_SIGNATURE
                + png_chunk(b"IHDR", ihdr)
                + png_chunk(b"IDAT", zlib.compress(b"\x05\x00\x00\x00\x00"))
                + png_chunk(b"IEND", b"")
            )
            path.write_bytes(content)
            with self.assertRaisesRegex(ValueError, "invalid filter type"):
                VALIDATOR.png_info(path)

    def test_duplicate_transparency_chunk_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "duplicate-trns.png"
            ihdr = struct.pack(">IIBBBBB", 1, 1, 8, 3, 0, 0, 0)
            chunks = (
                png_chunk(b"IHDR", ihdr)
                + png_chunk(b"PLTE", b"\x00\x00\x00")
                + png_chunk(b"tRNS", b"\x80")
                + png_chunk(b"tRNS", b"\x40")
                + png_chunk(b"IDAT", zlib.compress(b"\x00\x00"))
                + png_chunk(b"IEND", b"")
            )
            path.write_bytes(VALIDATOR.PNG_SIGNATURE + chunks)
            with self.assertRaisesRegex(ValueError, "more than one tRNS"):
                VALIDATOR.png_info(path)

    def test_grayscale_transparency_sample_must_fit_bit_depth(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad-gray-trns.png"
            ihdr = struct.pack(">IIBBBBB", 1, 1, 8, 0, 0, 0, 0)
            chunks = png_chunk(b"IHDR", ihdr) + png_chunk(b"tRNS", struct.pack(">H", 256))
            path.write_bytes(VALIDATOR.PNG_SIGNATURE + chunks)
            with self.assertRaisesRegex(ValueError, "exceeds its bit depth"):
                VALIDATOR.png_info(path)

    def test_chunk_type_must_use_valid_ascii_letters(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad-chunk-name.png"
            ihdr = struct.pack(">IIBBBBB", 1, 1, 8, 6, 0, 0, 0)
            chunks = png_chunk(b"IHDR", ihdr) + png_chunk(b"IDaT", zlib.compress(b"\x00\x00\x00\x00\x00"))
            path.write_bytes(VALIDATOR.PNG_SIGNATURE + chunks)
            with self.assertRaisesRegex(ValueError, "reserved lowercase bit"):
                VALIDATOR.png_info(path)

    def test_invalid_png_signature_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bad.png"
            path.write_bytes(b"not a png")
            with self.assertRaises(ValueError):
                VALIDATOR.png_info(path)


    def test_malformed_manifest_shapes_return_errors_instead_of_crashing(self):
        import copy
        import json
        from unittest.mock import patch

        manifest_path = Path(__file__).resolve().parents[1] / "Artwork" / "Exports" / "export-manifest.json"
        baseline = json.loads(manifest_path.read_text(encoding="utf-8"))
        malformed_payloads = [
            [],
            {**baseline, "target": []},
            {**baseline, "verified_export_rules": []},
            {**baseline, "outfits": {}},
            {**baseline, "outfits": [None]},
        ]

        bad_entry_types = copy.deepcopy(baseline)
        bad_entry_types["outfits"][0]["id"] = []
        bad_entry_types["outfits"][1]["source_svg"] = ["not", "a", "path"]
        bad_entry_types["outfits"][2]["status"] = "exported_pending_review"
        bad_entry_types["outfits"][2]["file"] = ["not", "a", "path"]
        malformed_payloads.append(bad_entry_types)

        with tempfile.TemporaryDirectory() as directory:
            temporary_manifest = Path(directory) / "export-manifest.json"
            for payload in malformed_payloads:
                with self.subTest(payload=payload):
                    temporary_manifest.write_text(json.dumps(payload), encoding="utf-8")
                    with patch.object(VALIDATOR, "MANIFEST", temporary_manifest):
                        errors = VALIDATOR.validate()
                    self.assertTrue(errors, "malformed manifest should fail validation")
                    self.assertTrue(all(isinstance(error, str) for error in errors))


    def test_headwear_manifest_declares_both_caps_and_eight_independent_views(self):
        import json
        manifest_path = Path(__file__).resolve().parents[1] / "Artwork" / "Exports" / "export-manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(len(manifest["headwear"]), 2)
        for hat in manifest["headwear"]:
            self.assertEqual(hat["status"], "not_exported")
            self.assertEqual(len(hat["views"]), 8)
            self.assertEqual([view["view"] for view in hat["views"]], list(VALIDATOR.EXPECTED_HAT_VIEWS))
            self.assertTrue(all(view["status"] == "not_exported" for view in hat["views"]))
            self.assertEqual(len({view["planned_export_path"] for view in hat["views"]}), 8)

    def test_headwear_rejects_missing_or_duplicate_directional_views(self):
        import copy
        import json
        from unittest.mock import patch
        manifest_path = Path(__file__).resolve().parents[1] / "Artwork" / "Exports" / "export-manifest.json"
        manifest = copy.deepcopy(json.loads(manifest_path.read_text(encoding="utf-8")))
        manifest["headwear"][0]["views"].pop()
        manifest["headwear"][1]["views"][1]["view"] = "main"
        with tempfile.TemporaryDirectory() as directory:
            temporary_manifest = Path(directory) / "export-manifest.json"
            temporary_manifest.write_text(json.dumps(manifest), encoding="utf-8")
            with patch.object(VALIDATOR, "MANIFEST", temporary_manifest):
                errors = VALIDATOR.validate()
        self.assertTrue(any("eight agreed views" in error for error in errors))

    def test_unexported_headwear_must_not_claim_png_metadata(self):
        import copy
        import json
        from unittest.mock import patch
        manifest_path = Path(__file__).resolve().parents[1] / "Artwork" / "Exports" / "export-manifest.json"
        manifest = copy.deepcopy(json.loads(manifest_path.read_text(encoding="utf-8")))
        manifest["headwear"][0]["views"][0]["file"] = "Artwork/Exports/Headwear/fake.png"
        with tempfile.TemporaryDirectory() as directory:
            temporary_manifest = Path(directory) / "export-manifest.json"
            temporary_manifest.write_text(json.dumps(manifest), encoding="utf-8")
            with patch.object(VALIDATOR, "MANIFEST", temporary_manifest):
                errors = VALIDATOR.validate()
        self.assertTrue(any("must be null while not_exported" in error for error in errors))

    def test_headwear_source_paths_and_ids_are_fixed(self):
        import copy
        import json
        from unittest.mock import patch
        manifest_path = Path(__file__).resolve().parents[1] / "Artwork" / "Exports" / "export-manifest.json"
        manifest = copy.deepcopy(json.loads(manifest_path.read_text(encoding="utf-8")))
        manifest["headwear"][0]["source_svg"] = "../outside.svg"
        with tempfile.TemporaryDirectory() as directory:
            temporary_manifest = Path(directory) / "export-manifest.json"
            temporary_manifest.write_text(json.dumps(manifest), encoding="utf-8")
            with patch.object(VALIDATOR, "MANIFEST", temporary_manifest):
                errors = VALIDATOR.validate()
        self.assertTrue(any("source_svg must be" in error for error in errors))

    def test_headwear_parent_cannot_claim_single_export_metadata(self):
        import copy
        import json
        from unittest.mock import patch

        manifest_path = Path(__file__).resolve().parents[1] / "Artwork" / "Exports" / "export-manifest.json"
        baseline = json.loads(manifest_path.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as directory:
            temporary_manifest = Path(directory) / "export-manifest.json"
            for field, value in (("file", "Artwork/Exports/Headwear/fake.png"), ("width", 300), ("height", 375), ("sha256", "0" * 64)):
                manifest = copy.deepcopy(baseline)
                manifest["headwear"][0][field] = value
                temporary_manifest.write_text(json.dumps(manifest), encoding="utf-8")
                with self.subTest(field=field):
                    with patch.object(VALIDATOR, "MANIFEST", temporary_manifest):
                        errors = VALIDATOR.validate()
                    self.assertTrue(any(f"top-level {field} must remain null" in error for error in errors))

    def test_headwear_parent_status_must_match_directional_export_statuses(self):
        import copy
        import json
        from unittest.mock import patch

        manifest_path = Path(__file__).resolve().parents[1] / "Artwork" / "Exports" / "export-manifest.json"
        baseline = json.loads(manifest_path.read_text(encoding="utf-8"))
        cases = [
            ("parent claims export while all views are pending", "exported_pending_review", "not_exported"),
            ("parent hides a declared export", "not_exported", "exported_pending_review"),
        ]
        with tempfile.TemporaryDirectory() as directory:
            temporary_manifest = Path(directory) / "export-manifest.json"
            for label, parent_status, view_status in cases:
                manifest = copy.deepcopy(baseline)
                manifest["headwear"][0]["status"] = parent_status
                manifest["headwear"][0]["views"][0]["status"] = view_status
                if view_status == "exported_pending_review":
                    # The status consistency assertion is independent of file validation.
                    manifest["headwear"][0]["views"][0]["file"] = "Artwork/Exports/Headwear/gray-jersey-cap.main.png"
                temporary_manifest.write_text(json.dumps(manifest), encoding="utf-8")
                with self.subTest(case=label):
                    with patch.object(VALIDATOR, "MANIFEST", temporary_manifest):
                        errors = VALIDATOR.validate()
                    self.assertTrue(any("status must be" in error for error in errors))


    def test_headwear_rejects_identical_png_content_for_distinct_views(self):
        import copy
        import hashlib
        import json
        from unittest.mock import patch

        repository_root = Path(__file__).resolve().parents[1]
        manifest_path = repository_root / "Artwork" / "Exports" / "export-manifest.json"
        manifest = copy.deepcopy(json.loads(manifest_path.read_text(encoding="utf-8")))
        duplicate_png = make_png(2, 2, 6)
        digest = hashlib.sha256(duplicate_png).hexdigest()

        with tempfile.TemporaryDirectory() as directory:
            temporary_root = Path(directory)
            temporary_manifest = temporary_root / "export-manifest.json"

            for outfit in manifest["outfits"]:
                source = temporary_root / outfit["source_svg"]
                source.parent.mkdir(parents=True, exist_ok=True)
                source.write_text("<svg/>", encoding="utf-8")

            for hat in manifest["headwear"]:
                source = temporary_root / hat["source_svg"]
                source.parent.mkdir(parents=True, exist_ok=True)
                source.write_text("<svg/>", encoding="utf-8")

            hat = manifest["headwear"][0]
            hat["status"] = "exported_pending_review"
            for view in hat["views"][:2]:
                view["status"] = "exported_pending_review"
                view["file"] = view["planned_export_path"]
                view["width"] = 2
                view["height"] = 2
                view["sha256"] = digest
                output = temporary_root / view["file"]
                output.parent.mkdir(parents=True, exist_ok=True)
                output.write_bytes(duplicate_png)

            temporary_manifest.write_text(json.dumps(manifest), encoding="utf-8")
            with patch.object(VALIDATOR, "ROOT", temporary_root), patch.object(
                VALIDATOR, "MANIFEST", temporary_manifest
            ):
                errors = VALIDATOR.validate()

        self.assertTrue(any("PNG content duplicates" in error for error in errors))


    def test_fungleapi_hat_template_stays_blocked_until_runtime_assets_are_verified(self):
        from pathlib import Path

        root = Path(__file__).resolve().parents[1]
        template_path = root / "Examples" / "FungleAPI" / "NWAHats.cs.template"
        template = template_path.read_text(encoding="utf-8")

        self.assertIn("#error NWA hat template is intentionally blocked", template)
        self.assertIn("private const float PixelsPerUnitToConfirm = 0f;", template)
        self.assertIn("TEMPLATE ONLY — not part of a build project and not installable.", template)

    def test_both_hat_registrations_remain_visor_clear_and_role_neutral(self):
        from pathlib import Path

        root = Path(__file__).resolve().parents[1]
        template = (root / "Examples" / "FungleAPI" / "NWAHats.cs.template").read_text(encoding="utf-8")

        self.assertIn("BlocksVisors = false", template)
        self.assertEqual(template.count("BlocksVisors = false"), 2)
        self.assertEqual(template.count("MatchPlayerColor = false"), 2)
        self.assertIn("ConfigureGrayJerseyCap", template)
        self.assertIn("ConfigureBlackStreetwearCap", template)
        self.assertNotIn("IsImpostor", template)
        self.assertNotIn("RoleType", template)

    def test_each_hat_maps_eight_distinct_resources_to_the_correct_view_slots(self):
        import re
        from pathlib import Path

        root = Path(__file__).resolve().parents[1]
        template = (root / "Examples" / "FungleAPI" / "NWAHats.cs.template").read_text(encoding="utf-8")
        expected_slots = (
            ("MainImage", "main"), ("BackImage", "back"),
            ("LeftMainImage", "left-main"), ("LeftBackImage", "left-back"),
            ("ClimbImage", "climb"), ("FloorImage", "floor"),
            ("LeftClimbImage", "left-climb"), ("LeftFloorImage", "left-floor"),
        )

        for method_name, variable_prefix, file_prefix in (
            ("ConfigureGrayJerseyCap", "", "gray-jersey-cap"),
            ("ConfigureBlackStreetwearCap", "Black", "black-streetwear-cap"),
        ):
            match = re.search(
                rf"private static void {method_name}\(HatViewData view\)\s*\{{(.*?)\n        \}}",
                template,
                re.DOTALL,
            )
            self.assertIsNotNone(match, method_name)
            body = match.group(1)
            for slot, view_name in expected_slots:
                source_view_name = view_name
                source = f"{variable_prefix}{slot}"
                if method_name == "ConfigureGrayJerseyCap":
                    # The gray cap is intentionally worn backwards: swap front/back
                    # and the corresponding left-facing pair. Other states use their
                    # own artwork, which must depict backwards wear as well.
                    reversed_slots = {
                        "MainImage": ("BackImage", "back"),
                        "BackImage": ("MainImage", "main"),
                        "LeftMainImage": ("LeftBackImage", "left-back"),
                        "LeftBackImage": ("LeftMainImage", "left-main"),
                    }
                    if slot in reversed_slots:
                        source, source_view_name = reversed_slots[slot]
                assignment = (
                    rf"view\.{slot}\s*=\s*RequireSprite\({source}, "
                    rf"nameof\(view\.{slot}\)\);"
                )
                self.assertRegex(body, assignment, f"{method_name} must map {slot}")

                resource = f"NWAArabic.Assets.Hats.{file_prefix}.{source_view_name}.png"
                declaration = (
                    rf"LateSprite {source}\s*=\s*"
                    rf'new LateSprite\("{re.escape(resource)}", PixelsPerUnitToConfirm\);'
                )
                self.assertRegex(template, declaration, f"{source} must load its matching {view_name} file")

        resource_names = re.findall(r'new LateSprite\("([^"]+)"', template)
        self.assertEqual(len(resource_names), 16)
        self.assertEqual(len(resource_names), len(set(resource_names)))

    def test_gray_cap_backwards_wear_is_explicitly_documented(self):
        from pathlib import Path

        root = Path(__file__).resolve().parents[1]
        review_doc = (root / "Docs" / "NWA-CAP-SPRITE-REVIEW.md").read_text(encoding="utf-8")
        self.assertIn("rear opening/adjustment strap must face the viewer", review_doc)
        self.assertIn("brim must point away behind the crewmate", review_doc)
        self.assertIn("brim and front NWA crown panel must face away", review_doc)
        self.assertIn("not a mirrored drawing", review_doc)

    def test_headwear_template_resource_names_match_manifest_views(self):
        import json
        import re

        root = Path(__file__).resolve().parents[1]
        manifest = json.loads((root / "Artwork" / "Exports" / "export-manifest.json").read_text(encoding="utf-8"))
        template = (root / "Examples" / "FungleAPI" / "NWAHats.cs.template").read_text(encoding="utf-8")
        expected_resources = {
            f"NWAArabic.Assets.Hats.{Path(view['planned_export_path']).name}"
            for hat in manifest["headwear"]
            for view in hat["views"]
        }
        declared_resources = set(re.findall(r'"(NWAArabic\.Assets\.Hats\.[^"]+)"', template))
        self.assertEqual(len(expected_resources), 16)
        self.assertEqual(declared_resources, expected_resources)

    def test_headwear_review_document_matches_manifest_export_names(self):
        import json

        root = Path(__file__).resolve().parents[1]
        manifest = json.loads((root / "Artwork" / "Exports" / "export-manifest.json").read_text(encoding="utf-8"))
        review_doc = (root / "Docs" / "NWA-CAP-SPRITE-REVIEW.md").read_text(encoding="utf-8")

        self.assertIn("`Artwork/Exports/Headwear/`", review_doc)
        for view_index, view_name in enumerate(VALIDATOR.EXPECTED_HAT_VIEWS):
            gray_path = manifest["headwear"][0]["views"][view_index]["planned_export_path"]
            black_path = manifest["headwear"][1]["views"][view_index]["planned_export_path"]
            gray_name = Path(gray_path).name
            black_name = Path(black_path).name
            expected_row = f"| {view_name} | `{gray_name}` | `{black_name}` |"
            with self.subTest(view=view_name):
                self.assertIn(expected_row, review_doc)
                self.assertEqual(review_doc.count(f"`{gray_name}`"), 1)
                self.assertEqual(review_doc.count(f"`{black_name}`"), 1)



    def test_headwear_manifest_records_gray_backwards_and_black_normal_wear(self):
        import json
        from pathlib import Path

        root = Path(__file__).resolve().parents[1]
        manifest = json.loads((root / "Artwork" / "Exports" / "export-manifest.json").read_text(encoding="utf-8"))
        gray = next(hat for hat in manifest["headwear"] if hat["id"] == "NWA_HAT_001")
        black = next(hat for hat in manifest["headwear"] if hat["id"] == "NWA_HAT_002")

        self.assertEqual(gray["wear_orientation"]["mode"], "worn_backwards")
        self.assertIn("rear_opening_and_adjustment_strap_face_viewer", gray["wear_orientation"]["front_facing_pose"])
        self.assertIn("brim_points_behind_crewmate", gray["wear_orientation"]["front_facing_pose"])
        self.assertIn("front_crown_panel_and_NWA_wordmark_face_away", gray["wear_orientation"]["rear_facing_pose"])
        self.assertIn("without_horizontal_mirroring", gray["wear_orientation"]["left_facing_views"])
        self.assertIn("independently_drawn", gray["wear_orientation"]["climb_and_floor_states"])

        self.assertEqual(black["wear_orientation"]["mode"], "worn_normally")
        self.assertIn("standard_forward_worn_direction", black["wear_orientation"]["note"])


    def test_validator_rejects_wrong_cap_wear_orientation_metadata(self):
        import copy
        import json
        from unittest.mock import patch

        source_manifest = Path(__file__).resolve().parents[1] / "Artwork" / "Exports" / "export-manifest.json"
        baseline = json.loads(source_manifest.read_text(encoding="utf-8"))
        cases = (
            ("gray cap", "NWA_HAT_001", "mode", "worn_normally", "must remain worn_backwards"),
            ("black cap", "NWA_HAT_002", "mode", "worn_backwards", "must remain worn_normally"),
            ("gray strap direction", "NWA_HAT_001", "front_facing_pose", "brim_points_toward_viewer", "does not preserve the approved backwards-wear brief"),
        )

        with tempfile.TemporaryDirectory() as directory:
            temporary_manifest = Path(directory) / "export-manifest.json"
            for label, hat_id, field, bad_value, expected_error in cases:
                with self.subTest(case=label):
                    manifest = copy.deepcopy(baseline)
                    hat = next(item for item in manifest["headwear"] if item["id"] == hat_id)
                    if field == "front_facing_pose":
                        hat["wear_orientation"][field] = bad_value
                    else:
                        hat["wear_orientation"][field] = bad_value
                    temporary_manifest.write_text(json.dumps(manifest), encoding="utf-8")
                    with patch.object(VALIDATOR, "MANIFEST", temporary_manifest):
                        errors = VALIDATOR.validate()
                    self.assertTrue(any(expected_error in error for error in errors), errors)


    def test_headwear_export_claim_requires_a_real_png_file(self):
        import copy
        from unittest.mock import patch

        root = Path(__file__).resolve().parents[1]
        manifest = json.loads((root / "Artwork" / "Exports" / "export-manifest.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as directory:
            temporary_root = Path(directory)
            for hat in manifest["headwear"]:
                source = root / hat["source_svg"]
                destination = temporary_root / hat["source_svg"]
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, destination)

            view = manifest["headwear"][0]["views"][0]
            view["status"] = "exported_pending_review"
            view["file"] = view["planned_export_path"]
            view["width"] = 128
            view["height"] = 128
            view["sha256"] = "0" * 64
            manifest_path = temporary_root / "export-manifest.json"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

            with patch.object(VALIDATOR, "ROOT", temporary_root), \\
                 patch.object(VALIDATOR, "MANIFEST", manifest_path):
                errors = VALIDATOR.validate()

        self.assertTrue(
            any("NWA_HAT_001/main: export PNG is missing" in error for error in errors),
            errors,
        )

    def test_headwear_not_exported_slots_cannot_claim_file_metadata(self):
        import copy
        from unittest.mock import patch

        root = Path(__file__).resolve().parents[1]
        source_manifest = root / "Artwork" / "Exports" / "export-manifest.json"
        manifest = json.loads(source_manifest.read_text(encoding="utf-8"))
        manifest["headwear"][0]["views"][0]["file"] = "Artwork/Exports/Headwear/gray-jersey-cap.main.png"

        with tempfile.TemporaryDirectory() as directory:
            manifest_path = Path(directory) / "export-manifest.json"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            with patch.object(VALIDATOR, "MANIFEST", manifest_path):
                errors = VALIDATOR.validate()

        self.assertTrue(
            any("NWA_HAT_001/main: file must be null while not_exported" in error for error in errors),
            errors,
        )


    def test_untracked_headwear_png_is_rejected(self):
        from unittest.mock import patch

        root = Path(__file__).resolve().parents[1]
        manifest = json.loads((root / "Artwork" / "Exports" / "export-manifest.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as directory:
            temporary_root = Path(directory)
            for hat in manifest["headwear"]:
                source = root / hat["source_svg"]
                destination = temporary_root / hat["source_svg"]
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, destination)

            export_directory = temporary_root / "Artwork" / "Exports" / "Headwear"
            export_directory.mkdir(parents=True)
            (export_directory / "unlisted-experiment.png").write_bytes(b"not a registered export")
            manifest_path = temporary_root / "Artwork" / "Exports" / "export-manifest.json"
            manifest_path.parent.mkdir(parents=True, exist_ok=True)
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")

            with patch.object(VALIDATOR, "ROOT", temporary_root), \\
                 patch.object(VALIDATOR, "MANIFEST", manifest_path):
                errors = VALIDATOR.validate()

        self.assertTrue(
            any("untracked headwear PNG" in error and "unlisted-experiment.png" in error for error in errors),
            errors,
        )


if __name__ == "__main__":
    unittest.main()
