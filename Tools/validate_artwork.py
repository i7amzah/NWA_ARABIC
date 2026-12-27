#!/usr/bin/env python3
"""Validate original NWA Arabic SVG concept artwork using Python's standard library."""

from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
import json

ROOT = Path(__file__).resolve().parents[1]
OUTFITS = ROOT / "Artwork" / "Concepts" / "Outfits"
EFFECTS = ROOT / "Artwork" / "Concepts" / "Effects"
MASTERS = ROOT / "Artwork" / "Masters" / "Outfits"
EFFECT_MASTERS = ROOT / "Artwork" / "Masters" / "Effects"
EXPECTED = {
    OUTFITS: {
        "black-edition.svg",
        "reverse-edition.svg",
        "shadow-edition.svg",
        "gray-edition.svg",
    },
    EFFECTS: {
        "silver-flash.svg",
        "light-pulse.svg",
        "gray-smoke.svg",
        "digital-dissolve.svg",
        "nwa-crown.svg",
    },
}
SVG_NS = "{http://www.w3.org/2000/svg}"
EXPECTED_MASTERS = {"black-edition.svg", "reverse-edition.svg", "shadow-edition.svg", "gray-edition.svg"}
EXPECTED_EFFECT_MASTERS = {"silver-flash.svg", "light-pulse.svg", "gray-smoke.svg", "digital-dissolve.svg", "nwa-crown.svg"}


def validate_file(path: Path) -> list[str]:
    errors = []
    try:
        tree = ET.parse(path)
    except (ET.ParseError, OSError) as exc:
        return [f"{path.relative_to(ROOT)}: invalid XML ({exc})"]

    root = tree.getroot()
    if root.tag != SVG_NS + "svg":
        errors.append(f"{path.relative_to(ROOT)}: root element is not SVG")
    if root.get("viewBox") != "0 0 512 512":
        errors.append(f"{path.relative_to(ROOT)}: expected viewBox 0 0 512 512")

    source = path.read_text(encoding="utf-8")
    if re.search(r"""<script\b|\bon[a-z]+\s*=|javascript:|(?:href|xlink:href)\s*=\s*["']https?://""", source, re.I):
        errors.append(f"{path.relative_to(ROOT)}: scripts, event handlers, and external URLs are not allowed")
    if not any(node.tag == SVG_NS + "title" and (node.text or "").strip() for node in root):
        errors.append(f"{path.relative_to(ROOT)}: missing accessible title")

    return errors




def validate_master_transparency(path: Path) -> list[str]:
    """Reject rasterized or non-transparent full-canvas backgrounds in clean outfit masters."""
    import math

    errors = []
    try:
        label = str(path.resolve().relative_to(ROOT))
    except ValueError:
        label = path.name
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as exc:
        return [f"{label}: invalid SVG ({exc})"]

    for node in root.iter():
        if node.tag == SVG_NS + "image":
            errors.append(f"{label}: clean visual masters must remain vector-only")
        if node.tag != SVG_NS + "rect":
            continue

        try:
            x, y, width, height = (
                float(node.get(name, default))
                for name, default in (("x", "0"), ("y", "0"), ("width", "0"), ("height", "0"))
            )
            opacity = float(node.get("opacity", "1"))
            fill_opacity = float(node.get("fill-opacity", "1"))
        except ValueError:
            errors.append(f"{label}: rectangle geometry and opacity must be numeric")
            continue

        if not all(math.isfinite(value) for value in (x, y, width, height, opacity, fill_opacity)):
            errors.append(f"{label}: rectangle geometry and opacity must be finite numbers")
            continue

        fill = node.get("fill", "#000000").strip().lower()
        has_visible_fill = fill not in {"none", "transparent"} and opacity * fill_opacity > 0
        covers_canvas = x <= 0 and y <= 0 and width >= 512 and height >= 512
        if covers_canvas and has_visible_fill:
            errors.append(f"{label}: full-canvas background prevents transparent export")
            break
    return errors


def validate_manifest() -> list[str]:
    manifest_path = ROOT / "Artwork" / "asset-manifest.json"
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"Artwork/asset-manifest.json: invalid or unreadable JSON ({exc})"]

    if not isinstance(manifest, dict):
        return ["manifest: root must be a JSON object"]

    errors = []
    rules = manifest.get("rules")
    if not isinstance(rules, dict):
        errors.append("manifest: rules must be a JSON object")
        rules = {}
    if rules.get("all_outfits_available_to_all_roles") is not True:
        errors.append("manifest: outfits must be available to all roles")
    if rules.get("role_revealing_visuals") is not False:
        errors.append("manifest: role-revealing visuals must be disabled")
    if rules.get("effects_non_graphic") is not True:
        errors.append("manifest: effects must be marked non-graphic")

    outfits = manifest.get("outfits")
    effects = manifest.get("effects")
    if not isinstance(outfits, list):
        errors.append("manifest: outfits must be a JSON array")
        outfits = []
    if not isinstance(effects, list):
        errors.append("manifest: effects must be a JSON array")
        effects = []
    if len(outfits) != 4:
        errors.append(f"manifest: expected exactly 4 outfits, found {len(outfits)}")
    if len(effects) != 5:
        errors.append(f"manifest: expected exactly 5 effects, found {len(effects)}")

    if manifest.get("asset_stage") != "visual_masters":
        errors.append("manifest: asset_stage must be visual_masters while clean masters exist and runtime exports are unverified")

    def valid_entries(entries: list, label: str) -> list[dict]:
        result = []
        for index, entry in enumerate(entries):
            if not isinstance(entry, dict):
                errors.append(f"manifest: {label}[{index}] must be a JSON object")
            else:
                result.append(entry)
        return result

    outfits = valid_entries(outfits, "outfits")
    effects = valid_entries(effects, "effects")
    for effect in effects:
        asset_id = effect.get("id", "<unknown>")
        if effect.get("non_graphic") is not True:
            errors.append(f"manifest: {asset_id} must be marked non_graphic")
        if effect.get("must_not_reveal_role") is not True:
            errors.append(f"manifest: {asset_id} must not reveal a player's role")

    expected_master_paths = {
        "NWA_OUTFIT_001": "Artwork/Masters/Outfits/black-edition.svg",
        "NWA_OUTFIT_002": "Artwork/Masters/Outfits/reverse-edition.svg",
        "NWA_OUTFIT_003": "Artwork/Masters/Outfits/shadow-edition.svg",
        "NWA_OUTFIT_004": "Artwork/Masters/Outfits/gray-edition.svg",
    }
    expected_effect_master_paths = {
        "NWA_FX_METALLIC": "Artwork/Masters/Effects/silver-flash.svg",
        "NWA_FX_ENERGY": "Artwork/Masters/Effects/light-pulse.svg",
        "NWA_FX_SMOKE": "Artwork/Masters/Effects/gray-smoke.svg",
        "NWA_FX_DIGITAL": "Artwork/Masters/Effects/digital-dissolve.svg",
        "NWA_FX_CROWN": "Artwork/Masters/Effects/nwa-crown.svg",
    }

    for entries, expected_paths, label in (
        (outfits, expected_master_paths, "outfit"),
        (effects, expected_effect_master_paths, "effect"),
    ):
        for asset in entries:
            asset_id = asset.get("id")
            if not isinstance(asset_id, str) or not asset_id:
                errors.append(f"manifest: {label} ID must be a nonempty string")
                asset_id = "<missing>"
            master = asset.get("visual_master")
            if not isinstance(master, str) or master != expected_paths.get(asset_id):
                errors.append(f"manifest: {asset_id} has a missing or unexpected visual_master path")
            else:
                try:
                    master_path = (ROOT / master).resolve()
                    if not master_path.is_relative_to(ROOT):
                        errors.append(f"manifest: visual master path escapes the repository: {master}")
                    elif not master_path.is_file():
                        errors.append(f"manifest: visual master file does not exist: {master}")
                except (OSError, RuntimeError, ValueError):
                    errors.append(f"manifest: visual master path is invalid: {master}")
            if asset.get("visual_master_status") != "clean_visual_master_only":
                errors.append(f"manifest: {asset_id} must remain clean_visual_master_only")
            if asset.get("game_export") is not None:
                errors.append(f"manifest: {asset_id} game_export must remain null until runtime requirements are verified")

    assets = outfits + effects
    ids = [asset.get("id") for asset in assets]
    valid_ids = [item for item in ids if isinstance(item, str) and item]
    if len(valid_ids) != len(set(valid_ids)) or len(valid_ids) != len(ids):
        errors.append("manifest: asset IDs must be present and unique")

    for asset in assets:
        asset_id = asset.get("id", "<unknown>")
        source = asset.get("source")
        if not isinstance(source, str) or not source:
            errors.append(f"manifest: missing or invalid source path for {asset_id}")
            continue
        try:
            source_path = (ROOT / source).resolve()
            if not source_path.is_relative_to(ROOT):
                errors.append(f"manifest: source path escapes the repository: {source}")
                continue
            if not source_path.is_file():
                errors.append(f"manifest: source file does not exist: {source}")
        except (OSError, RuntimeError, ValueError):
            errors.append(f"manifest: source path is invalid: {source}")
        if asset.get("status") != "concept_only":
            errors.append(f"manifest: {asset_id} must remain concept_only until export is verified")
        if asset.get("game_export") is not None:
            errors.append("manifest: game_export must remain null until framework specifications are confirmed")

    target = manifest.get("target_game")
    if not isinstance(target, dict):
        errors.append("manifest: target_game must be a JSON object")
    else:
        if target.get("steam_app_id") != 945360 or target.get("steam_build_id") != 26576233:
            errors.append("manifest: target Steam App ID or Build ID does not match the project target")
        if target.get("compatibility_verified") is not False:
            errors.append("manifest: compatibility must remain unverified until tested")

    return errors


def validate_outfit_catalog(catalog_path: Path | None = None, manifest_path: Path | None = None) -> list[str]:
    """Keep the public outfit catalog aligned with the artwork manifest."""
    catalog_path = catalog_path or (ROOT / "Cosmetics" / "Outfits" / "outfits.json")
    manifest_path = manifest_path or (ROOT / "Artwork" / "asset-manifest.json")
    try:
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"outfit catalog: invalid or unreadable JSON ({exc})"]

    errors = []
    if not isinstance(catalog, dict):
        return ["outfit catalog: root must be a JSON object"]
    if not isinstance(manifest, dict):
        return ["outfit catalog: artwork manifest root must be a JSON object"]

    catalog_outfits = catalog.get("outfits")
    manifest_outfits = manifest.get("outfits")
    if not isinstance(catalog_outfits, list):
        errors.append("outfit catalog: outfits must be a JSON array")
        catalog_outfits = []
    if not isinstance(manifest_outfits, list):
        errors.append("outfit catalog: artwork manifest outfits must be a JSON array")
        manifest_outfits = []

    def valid_entries(entries: list, label: str) -> list[dict]:
        valid = []
        for index, item in enumerate(entries):
            if not isinstance(item, dict):
                errors.append(f"outfit catalog: {label}[{index}] must be a JSON object")
            else:
                valid.append(item)
        return valid

    catalog_outfits = valid_entries(catalog_outfits, "outfits")
    manifest_outfits = valid_entries(manifest_outfits, "manifest outfits")
    expected_ids = {
        item.get("id") for item in manifest_outfits
        if isinstance(item.get("id"), str) and item.get("id")
    }
    catalog_ids = [
        item.get("id") for item in catalog_outfits
        if isinstance(item.get("id"), str) and item.get("id")
    ]

    if len(catalog_outfits) != 4:
        errors.append(f"outfit catalog: expected exactly 4 outfits, found {len(catalog_outfits)}")
    if len(catalog_ids) != len(catalog_outfits):
        errors.append("outfit catalog: every outfit must have a nonempty string ID")
    if len(catalog_ids) != len(set(catalog_ids)):
        errors.append("outfit catalog: outfit IDs must be unique")
    if set(catalog_ids) != expected_ids:
        errors.append("outfit catalog: IDs must match Artwork/asset-manifest.json")

    folders = [item.get("folder") for item in catalog_outfits]
    if any(not isinstance(folder, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9]*", folder) for folder in folders):
        errors.append("outfit catalog: folder names must be nonempty alphanumeric identifiers")
    elif len({folder.casefold() for folder in folders}) != len(folders):
        errors.append("outfit catalog: folder names must be unique, ignoring case")

    manifest_by_id = {
        item.get("id"): item for item in manifest_outfits
        if isinstance(item.get("id"), str) and item.get("id")
    }
    for outfit in catalog_outfits:
        asset_id = outfit.get("id")
        source = manifest_by_id.get(asset_id) if isinstance(asset_id, str) else None
        if source is None:
            continue
        if outfit.get("name") != source.get("name"):
            errors.append(f"outfit catalog: {asset_id} name differs from artwork manifest")
        if outfit.get("status") != "concept_only":
            errors.append(f"outfit catalog: {asset_id} must remain concept_only until runtime export is verified")

    if catalog.get("role_visibility_rule") != "All outfits are available to all roles; no role-specific visual distinction.":
        errors.append("outfit catalog: all outfits must remain role-neutral")
    return errors



def validate_effect_catalog(catalog_path: Path | None = None, manifest_path: Path | None = None) -> list[str]:
    """Keep the public effect catalog aligned with the manifest and role-neutral safeguards."""
    catalog_path = catalog_path or (ROOT / "Cosmetics" / "Effects" / "effects.json")
    manifest_path = manifest_path or (ROOT / "Artwork" / "asset-manifest.json")
    try:
        catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"effect catalog: invalid or unreadable JSON ({exc})"]

    errors = []
    if not isinstance(catalog, dict):
        return ["effect catalog: root must be a JSON object"]
    if not isinstance(manifest, dict):
        return ["effect catalog: artwork manifest root must be a JSON object"]

    catalog_effects = catalog.get("effects")
    manifest_effects = manifest.get("effects")
    if not isinstance(catalog_effects, list):
        errors.append("effect catalog: effects must be a JSON array")
        catalog_effects = []
    if not isinstance(manifest_effects, list):
        errors.append("effect catalog: artwork manifest effects must be a JSON array")
        manifest_effects = []

    def valid_entries(entries: list, label: str) -> list[dict]:
        valid = []
        for index, item in enumerate(entries):
            if not isinstance(item, dict):
                errors.append(f"effect catalog: {label}[{index}] must be a JSON object")
            else:
                valid.append(item)
        return valid

    catalog_effects = valid_entries(catalog_effects, "effects")
    manifest_effects = valid_entries(manifest_effects, "manifest effects")
    expected_by_id = {
        item.get("id"): item for item in manifest_effects
        if isinstance(item.get("id"), str) and item.get("id")
    }
    catalog_ids = [
        item.get("id") for item in catalog_effects
        if isinstance(item.get("id"), str) and item.get("id")
    ]
    manifest_ids = [
        item.get("id") for item in manifest_effects
        if isinstance(item.get("id"), str) and item.get("id")
    ]
    if len(manifest_ids) != len(manifest_effects):
        errors.append("effect catalog: every artwork manifest effect must have a nonempty string ID")
    if len(manifest_ids) != len(set(manifest_ids)):
        errors.append("effect catalog: artwork manifest effect IDs must be unique")

    if len(catalog_effects) != 5:
        errors.append(f"effect catalog: expected exactly 5 effects, found {len(catalog_effects)}")
    if len(catalog_ids) != len(catalog_effects):
        errors.append("effect catalog: every effect must have a nonempty string ID")
    if len(catalog_ids) != len(set(catalog_ids)):
        errors.append("effect catalog: effect IDs must be unique")
    if set(catalog_ids) != set(expected_by_id):
        errors.append("effect catalog: IDs must match Artwork/asset-manifest.json")

    if catalog.get("non_graphic") is not True:
        errors.append("effect catalog: all effects must be marked non_graphic")
    if catalog.get("must_not_reveal_role") is not True:
        errors.append("effect catalog: effects must not reveal a player's role")

    for effect in catalog_effects:
        asset_id = effect.get("id")
        source = expected_by_id.get(asset_id) if isinstance(asset_id, str) else None
        if source is None:
            continue
        if effect.get("name") != source.get("name"):
            errors.append(f"effect catalog: {asset_id} name differs from artwork manifest")
        if effect.get("status") != "concept_only":
            errors.append(f"effect catalog: {asset_id} must remain concept_only until runtime integration is verified")
        if effect.get("non_graphic") is not True:
            errors.append(f"effect catalog: {asset_id} must be marked non_graphic")
        if effect.get("must_not_reveal_role") is not True:
            errors.append(f"effect catalog: {asset_id} must not reveal a player's role")
        description = effect.get("description")
        if not isinstance(description, str) or not description.strip():
            errors.append(f"effect catalog: {asset_id} must have a nonempty description")

    return errors


def main() -> int:
    errors = validate_manifest() + validate_outfit_catalog() + validate_effect_catalog()
    checked = 0
    for folder, expected in EXPECTED.items():
        actual = {p.name for p in folder.glob("*.svg")}
        missing = sorted(expected - actual)
        unexpected = sorted(actual - expected)
        if missing:
            errors.append(f"{folder.relative_to(ROOT)}: missing files: {', '.join(missing)}")
        if unexpected:
            errors.append(f"{folder.relative_to(ROOT)}: unexpected SVG files: {', '.join(unexpected)}")
        for name in sorted(expected & actual):
            checked += 1
            errors.extend(validate_file(folder / name))

    master_files = {p.name for p in MASTERS.glob("*.svg")}
    missing_masters = sorted(EXPECTED_MASTERS - master_files)
    unexpected_masters = sorted(master_files - EXPECTED_MASTERS)
    if missing_masters:
        errors.append(f"Artwork/Masters/Outfits: missing files: {', '.join(missing_masters)}")
    if unexpected_masters:
        errors.append(f"Artwork/Masters/Outfits: unexpected SVG files: {', '.join(unexpected_masters)}")
    for name in sorted(EXPECTED_MASTERS & master_files):
        path = MASTERS / name
        checked += 1
        errors.extend(validate_file(path))
        errors.extend(validate_master_transparency(path))
        source = path.read_text(encoding="utf-8")
        if "<ellipse" in source or "<filter" in source:
            errors.append(f"{path.relative_to(ROOT)}: presentation ground/shadow elements must be removed")
        if "NWA • ARABIC" in source:
            errors.append(f"{path.relative_to(ROOT)}: presentation caption must be removed")
        if source.count('id="nwa-chest-wordmark"') != 1:
            errors.append(f"{path.relative_to(ROOT)}: expected one vector NWA chest wordmark")
        if re.search(r"<text\b", source):
            errors.append(f"{path.relative_to(ROOT)}: clean visual masters must not depend on external font rendering")
        if re.search(r'<text[^>]*>NWA • ARABIC</text>', source):
            errors.append(f"{path.relative_to(ROOT)}: presentation caption must not be used as the chest mark")

    effect_master_files = {p.name for p in EFFECT_MASTERS.glob("*.svg")}
    missing_effect_masters = sorted(EXPECTED_EFFECT_MASTERS - effect_master_files)
    unexpected_effect_masters = sorted(effect_master_files - EXPECTED_EFFECT_MASTERS)
    if missing_effect_masters:
        errors.append(f"Artwork/Masters/Effects: missing files: {', '.join(missing_effect_masters)}")
    if unexpected_effect_masters:
        errors.append(f"Artwork/Masters/Effects: unexpected SVG files: {', '.join(unexpected_effect_masters)}")
    for name in sorted(EXPECTED_EFFECT_MASTERS & effect_master_files):
        path = EFFECT_MASTERS / name
        checked += 1
        errors.extend(validate_file(path))
        errors.extend(validate_master_transparency(path))
        source = path.read_text(encoding="utf-8")
        if re.search(r"<text\\b", source):
            errors.append(f"{path.relative_to(ROOT)}: effect visual masters must use vector paths instead of font-dependent text")

    if errors:
        print("Artwork validation FAILED")
        print("\n".join(f"- {error}" for error in errors))
        return 1

    print(f"Artwork validation passed: {checked} SVG concept/master files checked.")
    print("Note: this validates source artwork only, not in-game sprite compatibility.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
