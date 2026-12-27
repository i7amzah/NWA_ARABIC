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

    def test_rejects_missing_modular_artwork_master(self):
        data = json.loads(CATALOG.read_text(encoding="utf-8"))
        data["designs"][0]["components"][0]["artwork_master"] = "Artwork/Masters/Modular/missing.svg"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "catalog.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            self.assertTrue(any("artwork master is missing" in error for error in validate(path)))


if __name__ == "__main__":
    unittest.main()
