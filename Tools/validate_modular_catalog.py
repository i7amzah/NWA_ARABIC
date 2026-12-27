#!/usr/bin/env python3
"""Validate the approved modular NWA cosmetic design catalog.

This validates repository metadata only. It does not claim game API support.
"""
from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "Cosmetics" / "Modular" / "modular-components.json"
ALLOWED_SLOTS = {"headwear", "face_accessory", "upper_body", "lower_body", "back_accessory"}
EXPECTED_REFERENCE_IDS = {f"NWA_REF_{index:03d}" for index in range(1, 6)}
EXPECTED_SET_IDS = {f"NWA_SET_{index:03d}" for index in range(1, 5)}
EXPECTED_COMPONENT_MASTERS = {
    "NWA_001_CAP": "Artwork/Masters/Modular/Headwear/nwa-cap-gray-jersey.svg",
    "NWA_002_CAP": "Artwork/Masters/Modular/Headwear/nwa-cap-black-streetwear.svg",
}
EXPECTED_CAP_TITLES = {
    "NWA_001_CAP": "NWA Gray Jersey Set Cap — Reference 001",
    "NWA_002_CAP": "NWA Black Streetwear Cap",
}
EXPECTED_CONCEPT_ART = {
    "NWA_001_FACE_COVER": "Artwork/Concepts/Components/nwa-face-covering-concept.svg",
    "NWA_002_FACE_COVER": "Artwork/Concepts/Components/nwa-gray-face-covering-concept.svg",
    "NWA_001_JERSEY": "Artwork/Concepts/Components/nwa-gray-jersey-concept.svg",
    "NWA_001_TROUSERS": "Artwork/Concepts/Components/nwa-gray-jersey-trousers-concept.svg",
    "NWA_001_BACKPACK": "Artwork/Concepts/Components/nwa-gray-jersey-backpack-concept.svg",
    "NWA_002_TSHIRT": "Artwork/Concepts/Components/nwa-black-streetwear-shirt-concept.svg",
    "NWA_002_TROUSERS": "Artwork/Concepts/Components/nwa-black-streetwear-trousers-concept.svg",
    "NWA_002_BACKPACK": "Artwork/Concepts/Components/nwa-black-streetwear-backpack-concept.svg",
    "NWA_003_HOODIE": "Artwork/Concepts/Components/nwa-light-gray-hoodie-concept.svg",
    "NWA_003_TROUSERS": "Artwork/Concepts/Components/nwa-light-gray-hoodie-trousers-concept.svg",
    "NWA_003_BACKPACK": "Artwork/Concepts/Components/nwa-light-gray-hoodie-backpack-concept.svg",
    "NWA_004_HOODIE": "Artwork/Concepts/Components/nwa-black-hoodie-concept.svg",
    "NWA_004_TROUSERS": "Artwork/Concepts/Components/nwa-black-hoodie-trousers-concept.svg",
    "NWA_004_BACKPACK": "Artwork/Concepts/Components/nwa-black-hoodie-backpack-concept.svg",
}


def validate_gray_cap_layout_candidate() -> list[str]:
    errors: list[str] = []
    candidate = ROOT / "Artwork/Masters/Modular/Headwear/nwa-cap-4x5-layout-candidate.svg"
    try:
        svg_root = ET.parse(candidate).getroot()
    except (ET.ParseError, OSError):
        return ["modular catalog: Gray Jersey 4:5 layout candidate is missing or invalid SVG"]
    title = svg_root.find("{http://www.w3.org/2000/svg}title")
    description = svg_root.find("{http://www.w3.org/2000/svg}desc")
    if title is None or (title.text or "").strip() != "NWA Gray Jersey Set Cap — 4:5 Layout Candidate":
        errors.append("modular catalog: 4:5 layout candidate title must identify the Gray Jersey cap")
    if description is None or "layout candidate only" not in (description.text or "").lower():
        errors.append("modular catalog: 4:5 layout candidate must be explicitly marked concept-only")
    if (svg_root.get("width"), svg_root.get("height"), svg_root.get("viewBox")) != ("300", "375", "0 0 300 375"):
        errors.append("modular catalog: 4:5 layout candidate must retain its declared 300x375 canvas")
    if any(node.tag == "{http://www.w3.org/2000/svg}image" for node in svg_root.iter()):
        errors.append("modular catalog: 4:5 layout candidate must remain vector-only")
    if any(node.tag == "{http://www.w3.org/2000/svg}rect" and node.get("width") == "300" and node.get("height") == "375" and node.get("fill", "black") not in ("none", "transparent") for node in svg_root.iter()):
        errors.append("modular catalog: 4:5 layout candidate must retain a transparent canvas")
    return errors

def validate(path: Path = CATALOG) -> list[str]:
    errors: list[str] = []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"modular catalog: cannot read valid JSON ({exc})"]

    if not isinstance(data, dict):
        return ["modular catalog: root must be a JSON object"]

    if data.get("catalog_status") != "design_catalog_only":
        errors.append("modular catalog: status must remain design_catalog_only")

    target = data.get("target")
    if not isinstance(target, dict) or target.get("steam_app_id") != 945360 or target.get("steam_build_id") != 26576233:
        errors.append("modular catalog: target game/build does not match NWA project")
    elif target.get("independent_slots_verified") is not False:
        errors.append("modular catalog: independent slot support must remain unverified")

    rules = data.get("rules")
    if not isinstance(rules, dict):
        errors.append("modular catalog: rules must be an object")
    else:
        if rules.get("independent_selection_required") is not True or rules.get("independent_removal_required") is not True:
            errors.append("modular catalog: independent selection and removal are required")
        if rules.get("role_neutral") is not True or rules.get("gold_allowed") is not False:
            errors.append("modular catalog: role-neutral and no-gold rules must be preserved")

    refs = data.get("approved_references")
    if not isinstance(refs, list):
        errors.append("modular catalog: approved_references must be an array")
        refs = []
    ref_ids = []
    for index, ref in enumerate(refs):
        if not isinstance(ref, dict):
            errors.append(f"modular catalog: reference {index} must be an object")
            continue
        ref_id, rel_path = ref.get("id"), ref.get("path")
        if not isinstance(ref_id, str) or not ref_id:
            errors.append(f"modular catalog: reference {index} has no valid ID")
        else:
            ref_ids.append(ref_id)
        if not isinstance(rel_path, str) or not rel_path:
            errors.append(f"modular catalog: reference {index} has no valid path")
        else:
            source = (ROOT / rel_path).resolve()
            if not source.is_relative_to(ROOT) or not source.is_file():
                errors.append(f"modular catalog: reference source is missing or unsafe: {rel_path}")
    if set(ref_ids) != EXPECTED_REFERENCE_IDS or len(ref_ids) != len(EXPECTED_REFERENCE_IDS):
        errors.append("modular catalog: exactly five unique approved reference IDs are required")

    designs = data.get("designs")
    if not isinstance(designs, list):
        errors.append("modular catalog: designs must be an array")
        designs = []
    set_ids, component_ids = [], []
    for index, design in enumerate(designs):
        if not isinstance(design, dict):
            errors.append(f"modular catalog: design {index} must be an object")
            continue
        design_id = design.get("id")
        if isinstance(design_id, str) and design_id:
            set_ids.append(design_id)
        else:
            errors.append(f"modular catalog: design {index} has no valid ID")
        if design.get("status") != "approved_reference_pending_separate_artwork":
            errors.append(f"modular catalog: {design_id} must remain pending separate artwork")
        components = design.get("components")
        if not isinstance(components, list) or not components:
            errors.append(f"modular catalog: {design_id} must contain components")
            continue
        for component in components:
            if not isinstance(component, dict):
                errors.append(f"modular catalog: {design_id} contains a malformed component")
                continue
            component_id = component.get("id")
            if isinstance(component_id, str) and component_id:
                component_ids.append(component_id)
            else:
                errors.append(f"modular catalog: {design_id} has a component without an ID")
            if component.get("slot") not in ALLOWED_SLOTS:
                errors.append(f"modular catalog: {design_id} has an unsupported/unknown slot label")
            for field in ("name", "description"):
                if not isinstance(component.get(field), str) or not component[field].strip():
                    errors.append(f"modular catalog: {design_id} component {field} must be nonempty")
            artwork_master = component.get("artwork_master")
            if component_id in EXPECTED_CONCEPT_ART:
                if artwork_master != EXPECTED_CONCEPT_ART[component_id]:
                    errors.append(f"modular catalog: {component_id} must reference its dedicated isolated concept artwork")
                if component.get("artwork_status") != "isolated_vector_concept_created_not_runtime_export":
                    errors.append(f"modular catalog: {component_id} must remain marked as concept-only artwork")
                if component.get("runtime_export") is not None:
                    errors.append(f"modular catalog: {component_id} must not claim a runtime export")
            elif component_id not in EXPECTED_COMPONENT_MASTERS:
                if artwork_master is not None:
                    errors.append(f"modular catalog: {component_id} must not point to a whole-outfit or unreviewed component master")
                if component.get("artwork_status") != "not_created_component_artwork_pending":
                    errors.append(f"modular catalog: {component_id} must remain explicitly pending individual artwork")
                if component.get("runtime_export") is not None:
                    errors.append(f"modular catalog: {component_id} must not claim a runtime export")
            if component_id in EXPECTED_COMPONENT_MASTERS and artwork_master != EXPECTED_COMPONENT_MASTERS[component_id]:
                errors.append(f"modular catalog: {component_id} must use its own approved-reference artwork master")
            if artwork_master is not None:
                if not isinstance(artwork_master, str) or not artwork_master:
                    errors.append(f"modular catalog: {component_id} artwork_master must be a nonempty path")
                else:
                    master_path = (ROOT / artwork_master).resolve()
                    if not master_path.is_relative_to(ROOT) or not master_path.is_file():
                        errors.append(f"modular catalog: {component_id} artwork master is missing or unsafe")
                    else:
                        try:
                            svg_root = ET.parse(master_path).getroot()
                            if svg_root.tag != "{http://www.w3.org/2000/svg}svg":
                                errors.append(f"modular catalog: {component_id} artwork master must be SVG")
                            if component_id in EXPECTED_CAP_TITLES:
                                title = svg_root.find("{http://www.w3.org/2000/svg}title")
                                if title is None or (title.text or "").strip() != EXPECTED_CAP_TITLES[component_id]:
                                    errors.append(f"modular catalog: {component_id} SVG title must identify its own approved design set")
                            allowed_viewboxes = {"0 0 512 512", "0 0 300 375"}
                            if svg_root.get("viewBox") not in allowed_viewboxes:
                                errors.append(f"modular catalog: {component_id} artwork master must use an approved 512 square or 300x375 layout viewBox")
                            if svg_root.get("viewBox") == "0 0 300 375" and (svg_root.get("width"), svg_root.get("height")) != ("300", "375"):
                                errors.append(f"modular catalog: {component_id} 4:5 candidate dimensions must be 300x375")
                            if any(node.tag == "{http://www.w3.org/2000/svg}image" for node in svg_root.iter()):
                                errors.append(f"modular catalog: {component_id} artwork master must remain vector-only")
                            element_ids = [node.get("id") for node in svg_root.iter() if node.get("id")]
                            if len(element_ids) != len(set(element_ids)):
                                errors.append(f"modular catalog: {component_id} SVG element IDs must be unique")
                            known_ids = set(element_ids)
                            local_refs = set()
                            for node in svg_root.iter():
                                if node.tag in ("{http://www.w3.org/2000/svg}script", "{http://www.w3.org/2000/svg}foreignObject"):
                                    errors.append(f"modular catalog: {component_id} SVG must not contain scripts or foreign content")
                                for attribute, value in node.attrib.items():
                                    if not isinstance(value, str):
                                        continue
                                    if attribute.lower().startswith("on"):
                                        errors.append(f"modular catalog: {component_id} SVG must not contain event-handler attributes")
                                    local_attribute = attribute.rsplit("}", 1)[-1].lower()
                                    if local_attribute == "src" or attribute == "{http://www.w3.org/XML/1998/namespace}base":
                                        errors.append(f"modular catalog: {component_id} SVG must not define external resource source/base attributes")
                                    if "@import" in value.lower():
                                        errors.append(f"modular catalog: {component_id} SVG must not import external stylesheets")
                                    for match in re.finditer(r"url\((.*?)\)", value):
                                        target = match.group(1).strip().strip(chr(34) + chr(39))
                                        if not target.startswith("#"):
                                            errors.append(f"modular catalog: {component_id} SVG must not load external resources")
                                        else:
                                            local_refs.add(target[1:])
                                    if attribute in ("href", "{http://www.w3.org/1999/xlink}href"):
                                        if value.startswith("#"):
                                            local_refs.add(value[1:])
                                        else:
                                            errors.append(f"modular catalog: {component_id} SVG must not load external resources")
                                    if attribute == "aria-labelledby":
                                        local_refs.update(value.split())
                                text_content = node.text or ""
                                if "@import" in text_content.lower():
                                    errors.append(f"modular catalog: {component_id} SVG must not import external stylesheets")
                                for match in re.finditer(r"url\((.*?)\)", text_content):
                                    target = match.group(1).strip().strip(chr(34) + chr(39))
                                    if not target.startswith("#"):
                                        errors.append(f"modular catalog: {component_id} SVG must not load external resources")
                                    else:
                                        local_refs.add(target[1:])
                            missing_refs = sorted(local_refs - known_ids)
                            if missing_refs:
                                errors.append(f"modular catalog: {component_id} SVG contains unresolved local references: {', '.join(missing_refs)}")
                            if any(node.tag == "{http://www.w3.org/2000/svg}rect" and node.get("width") in ("512", "300") and node.get("height") in ("512", "375") and node.get("fill", "black") not in ("none", "transparent") for node in svg_root.iter()):
                                errors.append(f"modular catalog: {component_id} artwork master must retain transparent canvas")
                        except (ET.ParseError, OSError):
                            errors.append(f"modular catalog: {component_id} artwork master is invalid SVG")
    if set(set_ids) != EXPECTED_SET_IDS or len(set_ids) != len(EXPECTED_SET_IDS):
        errors.append("modular catalog: exactly four unique approved design sets are required")
    for required_cap_id in EXPECTED_COMPONENT_MASTERS:
        if component_ids.count(required_cap_id) != 1:
            errors.append(f"modular catalog: required independent cap component {required_cap_id} must appear exactly once")
    if len(component_ids) != len(set(component_ids)):
        errors.append("modular catalog: component IDs must be unique")

    slot_support = data.get("slot_support")
    if not isinstance(slot_support, dict) or slot_support.get("target_build_runtime_verified") is not False:
        errors.append("modular catalog: target-build runtime support must remain unverified")
    else:
        slots = slot_support.get("slots")
        expected_slot_states = {
            "headwear": True,
            "face_accessory": True,
            "upper_body": False,
            "lower_body": False,
            "back_accessory": False,
        }
        if not isinstance(slots, dict):
            errors.append("modular catalog: slot_support.slots must be an object")
        else:
            for slot, expected_exists in expected_slot_states.items():
                entry = slots.get(slot)
                if not isinstance(entry, dict) or entry.get("api_category_exists") is not expected_exists:
                    errors.append(f"modular catalog: incorrect pinned API category evidence for {slot}")
    gates = data.get("implementation_gate")
    if not isinstance(gates, list) or not gates:
        errors.append("modular catalog: implementation_gate must explain pending runtime verification")
    errors.extend(validate_gray_cap_layout_candidate())
    return errors


if __name__ == "__main__":
    issues = validate()
    if issues:
        for issue in issues:
            print(f"ERROR: {issue}")
        raise SystemExit(1)
    print("Approved modular design catalog validated; runtime slot support remains unverified.")
