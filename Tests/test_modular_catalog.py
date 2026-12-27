import json
import tempfile
import unittest
from pathlib import Path

from Tools.validate_modular_catalog import CATALOG, validate


class ModularCatalogTests(unittest.TestCase):
    def test_current_catalog_validates_and_keeps_runtime_gate_closed(self):
        self.assertEqual(validate(), [])

    def test_rejects_missing_reference(self):
        data = json.loads(CATALOG.read_text(encoding="utf-8"))
        data["approved_references"][0]["path"] = "Artwork/does-not-exist.png"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "catalog.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("missing or unsafe" in error for error in validate(path)))

    def test_rejects_duplicate_component_ids(self):
        data = json.loads(CATALOG.read_text(encoding="utf-8"))
        data["designs"][1]["components"][0]["id"] = data["designs"][0]["components"][0]["id"]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "catalog.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("component IDs must be unique" in error for error in validate(path)))

    def test_rejects_claim_of_verified_independent_slots(self):
        data = json.loads(CATALOG.read_text(encoding="utf-8"))
        data["target"]["independent_slots_verified"] = True
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "catalog.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("must remain unverified" in error for error in validate(path)))

    def test_rejects_invented_upper_body_api_support(self):
        data = json.loads(CATALOG.read_text(encoding="utf-8"))
        data["slot_support"]["slots"]["upper_body"]["api_category_exists"] = True
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "catalog.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("upper_body" in error for error in validate(path)))

    def test_validator_requires_both_independent_cap_components(self):
        for design_index, component_index, missing_id in (
            (0, 0, "NWA_001_CAP"),
            (1, 0, "NWA_002_CAP"),
        ):
            data = json.loads(CATALOG.read_text(encoding="utf-8"))
            removed = data["designs"][design_index]["components"].pop(component_index)
            self.assertEqual(removed["id"], missing_id)
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / "catalog.json"
                path.write_text(json.dumps(data), encoding="utf-8")
                errors = validate(path)
            self.assertTrue(
                any(f"required independent cap component {missing_id}" in error for error in errors)
            )

    def test_cap_component_references_existing_vector_master(self):
        data = json.loads(CATALOG.read_text(encoding="utf-8"))
        cap = data["designs"][0]["components"][0]
        self.assertEqual(cap["id"], "NWA_001_CAP")
        self.assertEqual(cap["artwork_master"], "Artwork/Masters/Modular/Headwear/nwa-cap-gray-jersey.svg")
        self.assertTrue((CATALOG.parents[2] / cap["artwork_master"]).is_file())

    def test_4x5_layout_candidate_title_identifies_gray_jersey_cap(self):
        import xml.etree.ElementTree as ET
        candidate = CATALOG.parents[2] / "Artwork/Masters/Modular/Headwear/nwa-cap-4x5-layout-candidate.svg"
        root = ET.parse(candidate).getroot()
        title = root.find("{http://www.w3.org/2000/svg}title")
        self.assertIsNotNone(title)
        self.assertEqual((title.text or "").strip(), "NWA Gray Jersey Set Cap — 4:5 Layout Candidate")
        description = root.find("{http://www.w3.org/2000/svg}desc")
        self.assertIsNotNone(description)
        self.assertIn("layout candidate only", (description.text or "").lower())
        self.assertEqual((root.get("width"), root.get("height"), root.get("viewBox")), ("300", "375", "0 0 300 375"))
        self.assertFalse(any(node.tag == "{http://www.w3.org/2000/svg}image" for node in root.iter()))
        self.assertFalse(any(
            node.tag == "{http://www.w3.org/2000/svg}rect"
            and node.get("width") == "300" and node.get("height") == "375"
            and node.get("fill", "black") not in ("none", "transparent")
            for node in root.iter()
        ))

    def test_validator_rejects_mislabeled_4x5_layout_candidate(self):
        from unittest.mock import patch
        import xml.etree.ElementTree as ET
        candidate = CATALOG.parents[2] / "Artwork/Masters/Modular/Headwear/nwa-cap-4x5-layout-candidate.svg"
        original_parse = ET.parse
        with tempfile.TemporaryDirectory() as directory:
            altered_path = Path(directory) / "mislabelled-layout.svg"
            source = candidate.read_text(encoding="utf-8")
            altered_path.write_text(source.replace("NWA Gray Jersey Set Cap — 4:5 Layout Candidate", "NWA Black Baseball Cap", 1), encoding="utf-8")
            def parse_with_mislabel(path):
                if Path(path) == candidate:
                    return original_parse(altered_path)
                return original_parse(path)
            with patch("Tools.validate_modular_catalog.ET.parse", side_effect=parse_with_mislabel):
                errors = validate()
        self.assertTrue(any("4:5 layout candidate title must identify the Gray Jersey cap" in error for error in errors))

    def test_cap_has_unverified_4x5_layout_candidate(self):
        data = json.loads(CATALOG.read_text(encoding="utf-8"))
        cap = data["designs"][0]["components"][0]
        self.assertEqual(cap["artwork_layout_candidate"], "Artwork/Masters/Modular/Headwear/nwa-cap-4x5-layout-candidate.svg")
        self.assertEqual(cap["layout_candidate_status"], "community_convention_candidate_pending_target_build_verification")
        self.assertTrue((CATALOG.parents[2] / cap["artwork_layout_candidate"]).is_file())

    def test_rejects_missing_modular_artwork_master(self):
        data = json.loads(CATALOG.read_text(encoding="utf-8"))
        data["designs"][0]["components"][0]["artwork_master"] = "Artwork/Masters/Modular/missing.svg"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "catalog.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("artwork master is missing" in error for error in validate(path)))

    def test_rejects_whole_outfit_master_as_individual_component_art(self):
        data = json.loads(CATALOG.read_text(encoding="utf-8"))
        component = data["designs"][3]["components"][1]
        component["id"] = "NWA_TEST_PENDING_COMPONENT"
        component["artwork_master"] = "Artwork/Masters/Outfits/black-edition.svg"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "catalog.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("must not point to a whole-outfit" in error for error in validate(path)))

    def test_requires_explicit_pending_status_for_uncreated_component_art(self):
        data = json.loads(CATALOG.read_text(encoding="utf-8"))
        component = data["designs"][3]["components"][1]
        component["id"] = "NWA_TEST_PENDING_COMPONENT"
        component["artwork_master"] = None
        component["artwork_status"] = "ready"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "catalog.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("must remain explicitly pending individual artwork" in error for error in validate(path)))

    def test_rejects_runtime_export_claim_for_uncreated_component_art(self):
        data = json.loads(CATALOG.read_text(encoding="utf-8"))
        component = data["designs"][3]["components"][1]
        component["runtime_export"] = "Artwork/Exports/fake.png"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "catalog.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("must not claim a runtime export" in error for error in validate(path)))


    def test_all_created_component_concepts_are_linked_and_runtime_unverified(self):
        data = json.loads(CATALOG.read_text(encoding="utf-8"))
        root = CATALOG.parents[2]
        checked = 0
        for design in data["designs"]:
            for component in design["components"]:
                if component["artwork_status"] == "isolated_vector_concept_created_not_runtime_export":
                    self.assertTrue((root / component["artwork_master"]).is_file())
                    self.assertIsNone(component["runtime_export"])
                    checked += 1
        self.assertEqual(checked, 14)

    def test_cap_svg_titles_identify_their_own_design_sets(self):
        root = CATALOG.parents[2]
        expected = {
            "Artwork/Masters/Modular/Headwear/nwa-cap-gray-jersey.svg": "NWA Gray Jersey Set Cap — Reference 001",
            "Artwork/Masters/Modular/Headwear/nwa-cap-black-streetwear.svg": "NWA Black Streetwear Cap",
        }
        import xml.etree.ElementTree as ET
        for relative_path, expected_title in expected.items():
            svg = ET.parse(root / relative_path).getroot()
            title = svg.find("{http://www.w3.org/2000/svg}title")
            self.assertIsNotNone(title)
            self.assertEqual((title.text or "").strip(), expected_title)

    def test_validator_rejects_mislabeled_cap_master(self):
        from unittest.mock import patch
        import xml.etree.ElementTree as ET
        root = CATALOG.parents[2]
        cap_path = root / "Artwork/Masters/Modular/Headwear/nwa-cap-gray-jersey.svg"
        original_parse = ET.parse
        with tempfile.TemporaryDirectory() as directory:
            altered_path = Path(directory) / "mislabelled.svg"
            source = cap_path.read_text(encoding="utf-8")
            altered_path.write_text(
                source.replace("NWA Gray Jersey Set Cap — Reference 001", "NWA Black Baseball Cap", 1),
                encoding="utf-8",
            )
            def parse_with_mislabel(path):
                if Path(path) == cap_path:
                    return original_parse(altered_path)
                return original_parse(path)
            with patch("Tools.validate_modular_catalog.ET.parse", side_effect=parse_with_mislabel):
                errors = validate()
        self.assertTrue(any("SVG title must identify its own approved design set" in error for error in errors))

    def test_validator_rejects_duplicate_svg_element_ids(self):
        from unittest.mock import patch
        import xml.etree.ElementTree as ET
        root = CATALOG.parents[2]
        cap_path = root / "Artwork/Masters/Modular/Headwear/nwa-cap-gray-jersey.svg"
        original_parse = ET.parse
        with tempfile.TemporaryDirectory() as directory:
            altered_path = Path(directory) / "duplicate-id.svg"
            source = cap_path.read_text(encoding="utf-8")
            altered_path.write_text(source.replace('id="crown"', 'id="title"', 1), encoding="utf-8")
            def parse_with_duplicate(path):
                if Path(path) == cap_path:
                    return original_parse(altered_path)
                return original_parse(path)
            with patch("Tools.validate_modular_catalog.ET.parse", side_effect=parse_with_duplicate):
                errors = validate()
        self.assertTrue(any("SVG element IDs must be unique" in error for error in errors))

    def test_validator_rejects_unresolved_svg_local_references(self):
        from unittest.mock import patch
        import xml.etree.ElementTree as ET
        root = CATALOG.parents[2]
        cap_path = root / "Artwork/Masters/Modular/Headwear/nwa-cap-gray-jersey.svg"
        original_parse = ET.parse
        with tempfile.TemporaryDirectory() as directory:
            altered_path = Path(directory) / "broken-reference.svg"
            source = cap_path.read_text(encoding="utf-8")
            altered_path.write_text(source.replace("url(#crown)", "url(#missing-gradient)", 1), encoding="utf-8")
            def parse_with_broken_reference(path):
                if Path(path) == cap_path:
                    return original_parse(altered_path)
                return original_parse(path)
            with patch("Tools.validate_modular_catalog.ET.parse", side_effect=parse_with_broken_reference):
                errors = validate()
        self.assertTrue(any("unresolved local references" in error and "missing-gradient" in error for error in errors))

    def test_validator_rejects_external_svg_resources(self):
        from unittest.mock import patch
        import xml.etree.ElementTree as ET
        root = CATALOG.parents[2]
        cap_path = root / "Artwork/Masters/Modular/Headwear/nwa-cap-gray-jersey.svg"
        original_parse = ET.parse
        with tempfile.TemporaryDirectory() as directory:
            altered_path = Path(directory) / "external-resource.svg"
            source = cap_path.read_text(encoding="utf-8")
            injected = """<path d='M0 0' fill='url(https://example.com/gradient.svg#paint)'/>"""
            altered_path.write_text(source.replace("</svg>", injected + "\\n</svg>"), encoding="utf-8")
            def parse_with_external_resource(path):
                if Path(path) == cap_path:
                    return original_parse(altered_path)
                return original_parse(path)
            with patch("Tools.validate_modular_catalog.ET.parse", side_effect=parse_with_external_resource):
                errors = validate()
        self.assertTrue(any("must not load external resources" in error for error in errors))

    def test_validator_rejects_svg_event_handlers_and_css_imports(self):
        from unittest.mock import patch
        import xml.etree.ElementTree as ET
        root = CATALOG.parents[2]
        cap_path = root / "Artwork/Masters/Modular/Headwear/nwa-cap-gray-jersey.svg"
        original_parse = ET.parse
        with tempfile.TemporaryDirectory() as directory:
            altered_path = Path(directory) / "active-content.svg"
            source = cap_path.read_text(encoding="utf-8")
            injected = """<path d='M0 0' onload='alert(1)'/><style>@import url(https://example.com/theme.css); .x{fill:url(https://example.com/paint.svg#p);}</style>"""
            altered_path.write_text(source.replace("</svg>", injected + "\\n</svg>"), encoding="utf-8")
            def parse_with_active_content(path):
                if Path(path) == cap_path:
                    return original_parse(altered_path)
                return original_parse(path)
            with patch("Tools.validate_modular_catalog.ET.parse", side_effect=parse_with_active_content):
                errors = validate()
        self.assertTrue(any("event-handler attributes" in error for error in errors))
        self.assertTrue(any("import external stylesheets" in error for error in errors))

    def test_validator_rejects_svg_source_and_external_base_attributes(self):
        from unittest.mock import patch
        import xml.etree.ElementTree as ET
        cap_path = CATALOG.parents[2] / "Artwork/Masters/Modular/Headwear/nwa-cap-gray-jersey.svg"
        original_parse = ET.parse
        with tempfile.TemporaryDirectory() as directory:
            altered_path = Path(directory) / "source-base-attributes.svg"
            source = cap_path.read_text(encoding="utf-8")
            injected = """<path d='M0 0' src='https://example.com/asset.svg'/><g xml:base='https://example.com/'><path d='M0 0'/></g>"""
            altered_path.write_text(source.replace("</svg>", injected + "\\n</svg>"), encoding="utf-8")
            def parse_with_source_base(path):
                if Path(path) == cap_path:
                    return original_parse(altered_path)
                return original_parse(path)
            with patch("Tools.validate_modular_catalog.ET.parse", side_effect=parse_with_source_base):
                errors = validate()
        self.assertTrue(any("source/base attributes" in error for error in errors))

    def test_black_streetwear_cap_cannot_reuse_gray_jersey_cap_master(self):
        data = json.loads(CATALOG.read_text(encoding="utf-8"))
        cap = data["designs"][1]["components"][0]
        self.assertEqual(cap["id"], "NWA_002_CAP")
        self.assertEqual(cap["artwork_master"], "Artwork/Masters/Modular/Headwear/nwa-cap-black-streetwear.svg")
        self.assertNotEqual(cap["artwork_master"], data["designs"][0]["components"][0]["artwork_master"])
        self.assertEqual(cap["artwork_status"], "isolated_vector_master_created_pending_visual_review")
        data["designs"][1]["components"][0]["artwork_master"] = data["designs"][0]["components"][0]["artwork_master"]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "catalog.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("must use its own approved-reference artwork master" in error for error in validate(path)))


    def test_gray_jersey_cap_master_uses_gray_palette(self):
        root = CATALOG.parents[2]
        cap_path = root / "Artwork/Masters/Modular/Headwear/nwa-cap-gray-jersey.svg"
        source = cap_path.read_text(encoding="utf-8")
        self.assertIn('stop-color="#d2d5da"', source)
        self.assertIn('stop-color="#969ca5"', source)
        self.assertNotIn('stop-color="#454950"', source)

    def test_gray_cap_front_and_back_slots_are_reversed_in_template(self):
        root = CATALOG.parents[2]
        template = (root / "Examples/FungleAPI/NWAHats.cs.template").read_text(encoding="utf-8")
        gray_config = template.split("private static void ConfigureGrayJerseyCap", 1)[1].split(
            "private static void ConfigureBlackStreetwearCap", 1
        )[0]
        self.assertIn("view.MainImage = RequireSprite(BackImage", gray_config)
        self.assertIn("view.BackImage = RequireSprite(MainImage", gray_config)
        self.assertIn("view.LeftMainImage = RequireSprite(LeftBackImage", gray_config)
        self.assertIn("view.LeftBackImage = RequireSprite(LeftMainImage", gray_config)
        black_config = template.split("private static void ConfigureBlackStreetwearCap", 1)[1]
        self.assertIn("view.MainImage = RequireSprite(BlackMainImage", black_config)
        self.assertIn("view.BackImage = RequireSprite(BlackBackImage", black_config)

if __name__ == "__main__":
    unittest.main()
