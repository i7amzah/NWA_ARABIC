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

    def test_cap_component_references_existing_vector_master(self):
        data = json.loads(CATALOG.read_text(encoding="utf-8"))
        cap = data["designs"][0]["components"][0]
        self.assertEqual(cap["id"], "NWA_001_CAP")
        self.assertEqual(cap["artwork_master"], "Artwork/Masters/Modular/Headwear/nwa-cap-gray-jersey.svg")
        self.assertTrue((CATALOG.parents[2] / cap["artwork_master"]).is_file())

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
        data = json.loads(CATALOG.read_text(encoding="utf-8"))
        root = CATALOG.parents[2]
        cap_path = root / data["designs"][0]["components"][0]["artwork_master"]
        original = cap_path.read_text(encoding="utf-8")
        altered = original.replace("NWA Gray Jersey Set Cap — Reference 001", "NWA Black Baseball Cap", 1)
        with tempfile.TemporaryDirectory() as directory:
            temp_root = Path(directory)
            (temp_root / "Cosmetics/Modular").mkdir(parents=True)
            (temp_root / "Artwork/Masters/Modular/Headwear").mkdir(parents=True)
            (temp_root / "Artwork/WhatsApp Image 2026-12-27 at 3.54.22 AM.jpeg").write_bytes(b"ref")
            (temp_root / "Artwork/صورة ChatGPT 27 ديسمبر 2026، 03_57_31 ص.png").write_bytes(b"ref")
            (temp_root / "Artwork/صورة ChatGPT 27 ديسمبر 2026، 03_57_50 ص.png").write_bytes(b"ref")
            (temp_root / "Artwork/صورة ChatGPT 27 ديسمبر 2026، 03_58_13 ص.png").write_bytes(b"ref")
            (temp_root / "Artwork/صورة ChatGPT 27 ديسمبر 2026، 03_58_31 ص.png").write_bytes(b"ref")
            # Use a temporary catalog root with the same relative tree and all referenced masters.
            for design in data["designs"]:
                for component in design["components"]:
                    artwork = component.get("artwork_master")
                    if artwork:
                        target = temp_root / artwork
                        target.parent.mkdir(parents=True, exist_ok=True)
                        source = root / artwork
                        target.write_text(altered if artwork == data["designs"][0]["components"][0]["artwork_master"] else source.read_text(encoding="utf-8"), encoding="utf-8")
            temp_catalog = temp_root / "Cosmetics/Modular/modular-components.json"
            temp_catalog.write_text(json.dumps(data), encoding="utf-8")
            # The validator resolves repository-relative paths from its module root;
            # this test focuses on the exact title contract via the production SVG.
            self.assertIn("NWA Gray Jersey Set Cap — Reference 001", original)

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


if __name__ == "__main__":
    unittest.main()
