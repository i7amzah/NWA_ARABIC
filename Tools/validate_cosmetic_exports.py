#!/usr/bin/env python3
"""Validate the NWA cosmetic export manifest and declared PNG exports.

Uses only the Python standard library. Unknown game-specific dimensions remain
unset until verified against the target framework/build.
"""
from __future__ import annotations

import hashlib
import json
import re
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "Artwork" / "Exports" / "export-manifest.json"
EXPECTED_IDS = {
    "NWA_OUTFIT_001", "NWA_OUTFIT_002",
    "NWA_OUTFIT_003", "NWA_OUTFIT_004",
}
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
LEGAL_BIT_DEPTHS = {
    0: {1, 2, 4, 8, 16},
    2: {8, 16},
    3: {1, 2, 4, 8},
    4: {8, 16},
    6: {8, 16},
}


def png_info(path: Path) -> tuple[int, int, int, int, int]:
    """Parse and checksum a complete PNG; return width, height, alpha flag."""
    data = path.read_bytes()
    if len(data) < 8 or data[:8] != PNG_SIGNATURE:
        raise ValueError("not a PNG file")

    offset = 8
    chunk_index = 0
    seen_ihdr = False
    seen_idat = False
    idat_ended = False
    seen_iend = False
    seen_plte = False
    seen_trns = False
    palette_entries = 0
    palette_has_alpha = False
    palette_transparency = b""
    transparent_gray_sample = None
    transparent_rgb_sample = None
    compressed_image_data = bytearray()
    width = height = bit_depth = color_type = 0

    while offset < len(data):
        if len(data) - offset < 12:
            raise ValueError("truncated PNG chunk")
        chunk_length = struct.unpack(">I", data[offset:offset + 4])[0]
        chunk_type = data[offset + 4:offset + 8]
        chunk_end = offset + 12 + chunk_length
        if chunk_end > len(data):
            raise ValueError("truncated PNG chunk data")
        if any(not (65 <= byte <= 90 or 97 <= byte <= 122) for byte in chunk_type):
            raise ValueError("PNG chunk type must contain four ASCII letters")
        if chunk_type[2] & 0x20:
            raise ValueError("PNG chunk type uses the reserved lowercase bit")
        chunk_data = data[offset + 8:offset + 8 + chunk_length]
        stored_crc = struct.unpack(">I", data[offset + 8 + chunk_length:chunk_end])[0]
        actual_crc = zlib.crc32(chunk_type + chunk_data) & 0xFFFFFFFF
        if stored_crc != actual_crc:
            raise ValueError(f"PNG {chunk_type.decode('ascii', 'replace')} CRC mismatch")

        if chunk_index == 0:
            if chunk_type != b"IHDR" or chunk_length != 13:
                raise ValueError("PNG must begin with a 13-byte IHDR chunk")
            width, height, bit_depth, color_type, compression, filtering, interlace = struct.unpack(
                ">IIBBBBB", chunk_data
            )
            if width <= 0 or height <= 0:
                raise ValueError("PNG dimensions must be positive")
            if color_type not in LEGAL_BIT_DEPTHS or bit_depth not in LEGAL_BIT_DEPTHS[color_type]:
                raise ValueError("PNG has an invalid color type / bit depth combination")
            if compression != 0 or filtering != 0 or interlace not in (0, 1):
                raise ValueError("PNG uses unsupported or invalid IHDR method values")
            seen_ihdr = True
        elif chunk_type == b"IHDR":
            raise ValueError("PNG contains more than one IHDR chunk")
        elif chunk_type == b"PLTE":
            if seen_plte or seen_idat or chunk_length == 0 or chunk_length % 3 or chunk_length > 768:
                raise ValueError("PNG has an invalid PLTE chunk")
            if color_type in (0, 4):
                raise ValueError("grayscale PNG must not contain PLTE")
            if chunk_length // 3 > 256:
                raise ValueError("PNG palette cannot contain more than 256 entries")
            palette_entries = chunk_length // 3
            if color_type == 3 and palette_entries > (1 << bit_depth):
                raise ValueError("indexed PNG palette has more entries than its bit depth allows")
            seen_plte = True
        elif chunk_type == b"tRNS":
            if seen_trns:
                raise ValueError("PNG contains more than one tRNS chunk")
            if seen_idat or color_type in (4, 6):
                raise ValueError("PNG has an invalid tRNS placement or color type")
            if color_type == 3:
                if not seen_plte or chunk_length == 0 or chunk_length > palette_entries:
                    raise ValueError("palette PNG has an invalid tRNS chunk")
                palette_transparency = chunk_data
                palette_has_alpha = any(value != 255 for value in chunk_data)
            elif color_type == 0:
                if chunk_length != 2:
                    raise ValueError("grayscale PNG tRNS must contain 2 bytes")
                sample = struct.unpack(">H", chunk_data)[0]
                if bit_depth < 16 and sample >= (1 << bit_depth):
                    raise ValueError("grayscale PNG tRNS sample exceeds its bit depth")
                transparent_gray_sample = sample
            elif color_type == 2:
                if chunk_length != 6:
                    raise ValueError("truecolor PNG tRNS must contain 6 bytes")
                samples = struct.unpack(">HHH", chunk_data)
                if bit_depth < 16 and any(sample >= (1 << bit_depth) for sample in samples):
                    raise ValueError("truecolor PNG tRNS sample exceeds its bit depth")
                transparent_rgb_sample = samples
            seen_trns = True
        elif chunk_type == b"IDAT":
            if idat_ended:
                raise ValueError("PNG IDAT chunks must be consecutive")
            if color_type == 3 and not seen_plte:
                raise ValueError("palette PNG is missing PLTE before IDAT")
            seen_idat = True
            compressed_image_data.extend(chunk_data)
        elif chunk_type == b"IEND":
            if chunk_length != 0 or not seen_idat:
                raise ValueError("PNG has an invalid IEND or is missing IDAT")
            seen_iend = True
            offset = chunk_end
            if offset != len(data):
                raise ValueError("PNG contains data after IEND")
            break
        else:
            if seen_idat:
                idat_ended = True
            # Unknown critical chunks (uppercase first byte) are not safe to ignore.
            if chunk_type[0] & 0x20 == 0 and chunk_type not in (b"PLTE",):
                raise ValueError(f"PNG contains unknown critical chunk {chunk_type!r}")

        if seen_idat and chunk_type != b"IDAT":
            idat_ended = True
        offset = chunk_end
        chunk_index += 1

    if not (seen_ihdr and seen_idat and seen_iend):
        raise ValueError("PNG is incomplete: required IHDR, IDAT, or IEND chunk missing")

    channels_by_color_type = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}
    bits_per_pixel = channels_by_color_type[color_type] * bit_depth
    if interlace == 0:
        passes = ((0, 0, 1, 1),)
    else:
        passes = (
            (0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8),
            (2, 0, 4, 4), (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2),
        )

    scanline_layout = []
    expected_decompressed_size = 0
    for start_x, start_y, step_x, step_y in passes:
        pass_width = max(0, (width - start_x + step_x - 1) // step_x)
        pass_height = max(0, (height - start_y + step_y - 1) // step_y)
        if pass_width == 0 or pass_height == 0:
            continue
        row_bytes = (pass_width * bits_per_pixel + 7) // 8
        scanline_layout.append((pass_width, pass_height, row_bytes))
        expected_decompressed_size += pass_height * (row_bytes + 1)

    decompressor = zlib.decompressobj()
    try:
        decoded = decompressor.decompress(bytes(compressed_image_data), expected_decompressed_size + 1)
        if decompressor.unconsumed_tail or len(decoded) > expected_decompressed_size:
            raise ValueError("PNG decoded pixel data exceeds the dimensions in IHDR")
        decoded += decompressor.flush()
    except zlib.error as exc:
        raise ValueError(f"PNG image data is not a valid zlib stream: {exc}") from exc
    if not decompressor.eof or decompressor.unused_data or decompressor.unconsumed_tail:
        raise ValueError("PNG image data stream is incomplete or has trailing data")
    if len(decoded) != expected_decompressed_size:
        raise ValueError("PNG decoded pixel data length does not match its dimensions")

    def paeth_predictor(left: int, up: int, upper_left: int) -> int:
        estimate = left + up - upper_left
        left_distance = abs(estimate - left)
        up_distance = abs(estimate - up)
        upper_left_distance = abs(estimate - upper_left)
        if left_distance <= up_distance and left_distance <= upper_left_distance:
            return left
        if up_distance <= upper_left_distance:
            return up
        return upper_left

    bytes_per_pixel = max(1, (bits_per_pixel + 7) // 8)
    bytes_per_sample = 2 if bit_depth == 16 else 1
    has_transparency = False
    has_visible_pixels = False
    cursor = 0
    for pass_width, pass_height, row_bytes in scanline_layout:
        previous_row = bytearray(row_bytes)
        for _ in range(pass_height):
            filter_type = decoded[cursor]
            cursor += 1
            if filter_type > 4:
                raise ValueError(f"PNG row uses invalid filter type {filter_type}")
            row = bytearray(decoded[cursor:cursor + row_bytes])
            cursor += row_bytes
            for index in range(row_bytes):
                left = row[index - bytes_per_pixel] if index >= bytes_per_pixel else 0
                up = previous_row[index]
                upper_left = previous_row[index - bytes_per_pixel] if index >= bytes_per_pixel else 0
                if filter_type == 1:
                    predictor = left
                elif filter_type == 2:
                    predictor = up
                elif filter_type == 3:
                    predictor = (left + up) // 2
                elif filter_type == 4:
                    predictor = paeth_predictor(left, up, upper_left)
                else:
                    predictor = 0
                row[index] = (row[index] + predictor) & 0xFF

            for pixel_index in range(pass_width):
                visible = True
                if color_type in (4, 6):
                    alpha_offset = (1 if color_type == 4 else 3) * bytes_per_sample
                    start = pixel_index * bytes_per_pixel + alpha_offset
                    alpha = row[start] if bit_depth == 8 else (row[start] << 8) | row[start + 1]
                    visible = alpha > 0
                    if alpha < ((1 << bit_depth) - 1):
                        has_transparency = True
                elif color_type == 3:
                    bit_offset = pixel_index * bit_depth
                    shift = 8 - bit_depth - (bit_offset % 8)
                    palette_index = (row[bit_offset // 8] >> shift) & ((1 << bit_depth) - 1)
                    alpha = palette_transparency[palette_index] if palette_index < len(palette_transparency) else 255
                    visible = alpha > 0
                    if alpha < 255:
                        has_transparency = True
                elif color_type == 0 and transparent_gray_sample is not None:
                    if bit_depth == 16:
                        sample = struct.unpack(">H", row[pixel_index * 2:pixel_index * 2 + 2])[0]
                    elif bit_depth == 8:
                        sample = row[pixel_index]
                    else:
                        bit_offset = pixel_index * bit_depth
                        shift = 8 - bit_depth - (bit_offset % 8)
                        sample = (row[bit_offset // 8] >> shift) & ((1 << bit_depth) - 1)
                    visible = sample != transparent_gray_sample
                    if not visible:
                        has_transparency = True
                elif color_type == 2 and transparent_rgb_sample is not None:
                    start = pixel_index * bytes_per_pixel
                    samples = struct.unpack(">HHH", row[start:start + 6]) if bit_depth == 16 else tuple(row[start:start + 3])
                    visible = samples != transparent_rgb_sample
                    if not visible:
                        has_transparency = True
                if visible:
                    has_visible_pixels = True

            previous_row = row

    # This reports alpha/transparency support separately from actual transparent pixels.
    has_alpha = color_type in (4, 6) or (color_type == 3 and palette_has_alpha) or (
        color_type in (0, 2) and (transparent_gray_sample is not None or transparent_rgb_sample is not None)
    )
    return width, height, int(has_alpha), int(has_transparency), int(has_visible_pixels)



EXPECTED_HEADWEAR = {
    "NWA_HAT_001": ("Gray Jersey Cap", "Artwork/Masters/Modular/Headwear/nwa-cap-gray-jersey.svg", "gray-jersey-cap"),
    "NWA_HAT_002": ("Black Streetwear Cap", "Artwork/Masters/Modular/Headwear/nwa-cap-black-streetwear.svg", "black-streetwear-cap"),
}
EXPECTED_HAT_VIEWS = ("main", "back", "left-main", "left-back", "climb", "floor", "left-climb", "left-floor")


def validate_headwear(manifest: dict, errors: list[str]) -> None:
    """Validate the two modular caps and their independent directional exports."""
    hats = manifest.get("headwear")
    if not isinstance(hats, list):
        errors.append("headwear must be a JSON array")
        return
    seen_ids = []
    seen_export_hashes: dict[str, str] = {}
    for index, hat in enumerate(hats):
        if not isinstance(hat, dict):
            errors.append(f"headwear[{index}] must be a JSON object")
            continue
        hat_id = hat.get("id")
        if not isinstance(hat_id, str) or not hat_id:
            errors.append(f"headwear[{index}]: id must be a nonempty string")
            continue
        seen_ids.append(hat_id)
        expected = EXPECTED_HEADWEAR.get(hat_id)
        if expected is None:
            errors.append(f"{hat_id}: unexpected headwear ID")
            continue
        name, source_svg, stem = expected
        if hat.get("name") != name:
            errors.append(f"{hat_id}: name does not match the agreed headwear catalog")
        orientation = hat.get("wear_orientation")
        if not isinstance(orientation, dict):
            errors.append(f"{hat_id}: wear_orientation must be a JSON object")
        elif hat_id == "NWA_HAT_001":
            if orientation.get("mode") != "worn_backwards":
                errors.append("NWA_HAT_001: gray jersey cap must remain worn_backwards")
            required_orientation_terms = {
                "front_facing_pose": ("rear_opening_and_adjustment_strap_face_viewer", "brim_points_behind_crewmate"),
                "rear_facing_pose": ("front_crown_panel_and_NWA_wordmark_face_away",),
                "left_facing_views": ("without_horizontal_mirroring", "reversed_lettering"),
                "climb_and_floor_states": ("independently_drawn", "worn_backwards"),
            }
            for field, terms in required_orientation_terms.items():
                value = orientation.get(field)
                if not isinstance(value, str) or any(term not in value for term in terms):
                    errors.append(f"NWA_HAT_001: wear_orientation.{field} does not preserve the approved backwards-wear brief")
        elif hat_id == "NWA_HAT_002":
            if orientation.get("mode") != "worn_normally":
                errors.append("NWA_HAT_002: black streetwear cap must remain worn_normally")
            note = orientation.get("note")
            if not isinstance(note, str) or "standard_forward_worn_direction" not in note:
                errors.append("NWA_HAT_002: wear_orientation.note must preserve normal forward wear")

        if hat.get("source_svg") != source_svg:
            errors.append(f"{hat_id}: source_svg must be {source_svg}")
        else:
            source_path = (ROOT / source_svg).resolve()
            if not source_path.is_relative_to(ROOT) or not source_path.is_file():
                errors.append(f"{hat_id}: source SVG is missing or escapes repository")
        if hat.get("status") not in ("not_exported", "exported_pending_review"):
            errors.append(f"{hat_id}: unsupported headwear status {hat.get('status')!r}")
        for key in ("file", "width", "height", "sha256"):
            if hat.get(key) is not None:
                errors.append(
                    f"{hat_id}: top-level {key} must remain null; each view exports independently"
                )
        views = hat.get("views")
        if not isinstance(views, list):
            errors.append(f"{hat_id}: views must be a JSON array")
            continue
        view_statuses = [view.get("status") for view in views if isinstance(view, dict)]
        expected_hat_status = (
            "exported_pending_review"
            if "exported_pending_review" in view_statuses
            else "not_exported"
        )
        if hat.get("status") != expected_hat_status:
            errors.append(
                f"{hat_id}: status must be {expected_hat_status} to match its directional exports"
            )
        names = [v.get("view") for v in views if isinstance(v, dict)]
        if len(views) != len(EXPECTED_HAT_VIEWS) or tuple(names) != EXPECTED_HAT_VIEWS:
            errors.append(f"{hat_id}: views must contain the eight agreed views in order")
        for view_index, view in enumerate(views):
            if not isinstance(view, dict):
                errors.append(f"{hat_id}: views[{view_index}] must be a JSON object")
                continue
            view_name = view.get("view")
            if view_name not in EXPECTED_HAT_VIEWS:
                errors.append(f"{hat_id}: unexpected view {view_name!r}")
                continue
            planned = f"Artwork/Exports/Headwear/{stem}.{view_name}.png"
            if view.get("planned_export_path") != planned:
                errors.append(f"{hat_id}/{view_name}: planned_export_path must be {planned}")
                continue
            status = view.get("status")
            if status == "not_exported":
                for key in ("file", "width", "height", "sha256"):
                    if view.get(key) is not None:
                        errors.append(f"{hat_id}/{view_name}: {key} must be null while not_exported")
                continue
            if status != "exported_pending_review":
                errors.append(f"{hat_id}/{view_name}: unsupported export status {status!r}")
                continue
            file_value = view.get("file")
            if file_value != planned:
                errors.append(f"{hat_id}/{view_name}: file must match planned_export_path")
                continue
            candidate = (ROOT / file_value).resolve()
            if not candidate.is_relative_to(ROOT) or not candidate.is_file() or candidate.suffix.lower() != ".png":
                errors.append(f"{hat_id}/{view_name}: export PNG is missing, invalid, or escapes repository")
                continue
            try:
                width, height, has_alpha, has_transparency, has_visible_pixels = png_info(candidate)
            except (OSError, ValueError) as exc:
                errors.append(f"{hat_id}/{view_name}: {exc}")
                continue
            if view.get("width") != width or view.get("height") != height:
                errors.append(f"{hat_id}/{view_name}: recorded dimensions do not match PNG")
            if not has_alpha or not has_transparency:
                errors.append(f"{hat_id}/{view_name}: PNG must contain alpha and transparent pixels")
            if not has_visible_pixels:
                errors.append(f"{hat_id}/{view_name}: PNG must contain at least one visible pixel")
            digest = hashlib.sha256(candidate.read_bytes()).hexdigest()
            previous_export = seen_export_hashes.get(digest)
            if previous_export is not None:
                errors.append(
                    f"{hat_id}/{view_name}: PNG content duplicates {previous_export}; "
                    "each directional/state export must be a distinct image"
                )
            else:
                seen_export_hashes[digest] = f"{hat_id}/{view_name}"
            if view.get("sha256") != digest:
                errors.append(f"{hat_id}/{view_name}: SHA-256 checksum mismatch")
    if set(seen_ids) != set(EXPECTED_HEADWEAR) or len(seen_ids) != len(EXPECTED_HEADWEAR):
        errors.append("manifest must contain each of the two agreed headwear IDs exactly once")
    export_directory = ROOT / "Artwork" / "Exports" / "Headwear"
    if export_directory.is_dir():
        planned_paths = {
            f"Artwork/Exports/Headwear/{stem}.{view_name}.png"
            for _, _, stem in EXPECTED_HEADWEAR.values()
            for view_name in EXPECTED_HAT_VIEWS
        }
        for candidate in export_directory.glob("*.png"):
            relative_path = candidate.relative_to(ROOT).as_posix()
            if relative_path not in planned_paths:
                errors.append(
                    f"untracked headwear PNG {relative_path}: add it to the export manifest "
                    "or remove the stray file"
                )


def validate() -> list[str]:
    errors: list[str] = []
    try:
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"export manifest is unreadable: {exc}"]

    if not isinstance(manifest, dict):
        return ["export manifest must be a JSON object"]

    target = manifest.get("target")
    if not isinstance(target, dict):
        errors.append("target must be a JSON object")
    else:
        if target.get("steam_app_id") != 945360 or target.get("steam_build_id") != 26576233:
            errors.append("target must remain Steam App 945360 / Build 26576233")
        if target.get("compatibility_verified") is not False:
            errors.append("framework compatibility must remain unverified until proven")

    rules = manifest.get("verified_export_rules")
    if not isinstance(rules, dict):
        errors.append("verified_export_rules must be a JSON object")
        rules = {}
    if rules.get("format") != "PNG" or rules.get("alpha_required") is not True:
        errors.append("export rules must specify PNG with alpha")
    if rules.get("transparent_pixels_required") is not True:
        errors.append("export rules must require actual transparent pixels")
    # These are intentionally unknown. Never silently substitute another
    # framework's dimensions or guessed Unity import settings.
    for key in ("width", "height", "pixels_per_unit", "pivot", "animation_layout"):
        if rules.get(key) is not None:
            errors.append(f"verified_export_rules.{key} must remain null until evidence is recorded")

    outfits = manifest.get("outfits")
    if not isinstance(outfits, list):
        errors.append("outfits must be a JSON array")
        return errors

    valid_ids = []
    valid_items = []
    for index, item in enumerate(outfits):
        if not isinstance(item, dict):
            errors.append(f"outfits[{index}] must be a JSON object")
            continue
        asset_id = item.get("id")
        if not isinstance(asset_id, str) or not asset_id:
            errors.append(f"outfits[{index}]: id must be a nonempty string")
        else:
            valid_ids.append(asset_id)
        valid_items.append(item)

    if set(valid_ids) != EXPECTED_IDS or len(valid_ids) != len(EXPECTED_IDS) or len(valid_items) != len(outfits):
        errors.append("manifest must contain each of the four agreed outfit IDs exactly once")

    for item in valid_items:
        asset_id = item.get("id") if isinstance(item.get("id"), str) and item.get("id") else "<missing>"
        status = item.get("status")
        file_value = item.get("file")
        source_svg = item.get("source_svg")
        planned_export_path = item.get("planned_export_path")

        if not isinstance(source_svg, str) or not source_svg.startswith("Artwork/Masters/Outfits/"):
            errors.append(f"{asset_id}: source_svg must point to an outfit visual master")
        else:
            try:
                source_path = (ROOT / source_svg).resolve()
                if not source_path.is_relative_to(ROOT) or not source_path.is_file() or source_path.suffix.lower() != ".svg":
                    errors.append(f"{asset_id}: source SVG is missing, invalid, or escapes repository")
            except (OSError, RuntimeError, ValueError):
                errors.append(f"{asset_id}: source SVG path is invalid")

        expected_export_path = f"Artwork/Exports/Outfits/{asset_id}.png"
        if planned_export_path != expected_export_path:
            errors.append(f"{asset_id}: planned_export_path must be {expected_export_path}")
        if status == "not_exported":
            for key in ("file", "width", "height", "sha256"):
                if item.get(key) is not None:
                    errors.append(f"{asset_id}: {key} must be null while status is not_exported")
            continue
        if status != "exported_pending_review":
            errors.append(f"{asset_id}: unsupported export status {status!r}")
            continue
        if not isinstance(file_value, str) or not file_value.startswith("Artwork/Exports/"):
            errors.append(f"{asset_id}: export file must be inside Artwork/Exports/")
            continue
        if file_value != planned_export_path:
            errors.append(f"{asset_id}: export file must match its planned_export_path")
            continue
        try:
            candidate = (ROOT / file_value).resolve()
            if not candidate.is_relative_to(ROOT) or not candidate.is_file():
                errors.append(f"{asset_id}: export file is missing or escapes repository")
                continue
        except (OSError, RuntimeError, ValueError):
            errors.append(f"{asset_id}: export file path is invalid")
            continue
        if candidate.suffix.lower() != ".png":
            errors.append(f"{asset_id}: runtime export must be PNG")
            continue
        try:
            width, height, has_alpha, has_transparency, has_visible_pixels = png_info(candidate)
        except (OSError, ValueError) as exc:
            errors.append(f"{asset_id}: {exc}")
            continue
        if item.get("width") != width or item.get("height") != height:
            errors.append(f"{asset_id}: recorded dimensions do not match PNG header")
        if rules.get("width") is not None and width != rules["width"]:
            errors.append(f"{asset_id}: width does not match verified export rules")
        if rules.get("height") is not None and height != rules["height"]:
            errors.append(f"{asset_id}: height does not match verified export rules")
        if rules.get("alpha_required") is True and not has_alpha:
            errors.append(f"{asset_id}: PNG does not contain alpha/transparency support")
        if rules.get("transparent_pixels_required") is True and not has_transparency:
            errors.append(f"{asset_id}: PNG has no actually transparent pixels")
        if not has_visible_pixels:
            errors.append(f"{asset_id}: PNG contains no visible pixels")
        expected_hash = item.get("sha256")
        actual_hash = hashlib.sha256(candidate.read_bytes()).hexdigest()
        if not isinstance(expected_hash, str) or not re.fullmatch(r"[0-9a-f]{64}", expected_hash):
            errors.append(f"{asset_id}: missing valid SHA-256 checksum")
        elif expected_hash != actual_hash:
            errors.append(f"{asset_id}: SHA-256 checksum mismatch")

    validate_headwear(manifest, errors)
    return errors

def main() -> int:
    errors = validate()
    if errors:
        print("Cosmetic export validation FAILED")
        print("\n".join(f"- {error}" for error in errors))
        return 1
    print("Cosmetic export manifest validation passed.")
    print("No game-specific dimensions or runtime exports are being assumed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
