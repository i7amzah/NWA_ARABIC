import json
import tempfile
import unittest
from pathlib import Path

from Tools.validate_artwork import validate_effect_catalog


class EffectCatalogValidationTests(unittest.TestCase):
    def inputs(self, directory):
        names = ("Silver Flash", "Light Pulse", "Gray Smoke", "Digital Dissolve", "NWA Crown")
        ids = ("NWA_FX_METALLIC", "NWA_FX_ENERGY", "NWA_FX_SMOKE", "NWA_FX_DIGITAL", "NWA_FX_CROWN")
        entries = [
            {"id": asset_id, "name": name, "status": "concept_only",
             "description": "Original visual concept.", "non_graphic": True,
             "must_not_reveal_role": True}
            for asset_id, name in zip(ids, names)
        ]
        catalog = {"effects": entries, "non_graphic": True, "must_not_reveal_role": True}
        manifest = {"effects": [{"id": e["id"], "name": e["name"]} for e in entries]}
        cp, mp = directory / "effects.json", directory / "manifest.json"
        cp.write_text(json.dumps(catalog), encoding="utf-8")
        mp.write_text(json.dumps(manifest), encoding="utf-8")
        return cp, mp, catalog

    def test_accepts_matching_catalog(self):
        with tempfile.TemporaryDirectory() as tmp:
            cp, mp, _ = self.inputs(Path(tmp))
            self.assertEqual(validate_effect_catalog(cp, mp), [])

    def test_rejects_invalid_effect_fields(self):
        for field, value in (("id", "UNKNOWN"), ("name", "Wrong"),
                             ("status", "ready"), ("description", " "),
                             ("non_graphic", False), ("must_not_reveal_role", False)):
            with self.subTest(field=field), tempfile.TemporaryDirectory() as tmp:
                cp, mp, catalog = self.inputs(Path(tmp))
                catalog["effects"][0][field] = value
                cp.write_text(json.dumps(catalog), encoding="utf-8")
                self.assertTrue(validate_effect_catalog(cp, mp))

    def test_rejects_duplicate_ids_and_missing_flags(self):
        with tempfile.TemporaryDirectory() as tmp:
            cp, mp, catalog = self.inputs(Path(tmp))
            catalog["effects"][1]["id"] = catalog["effects"][0]["id"]
            del catalog["non_graphic"]
            cp.write_text(json.dumps(catalog), encoding="utf-8")
            errors = validate_effect_catalog(cp, mp)
            self.assertTrue(any("unique" in e for e in errors))
            self.assertTrue(any("non_graphic" in e for e in errors))

    def test_rejects_duplicate_manifest_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            cp, mp, _ = self.inputs(Path(tmp))
            manifest = json.loads(mp.read_text(encoding="utf-8"))
            manifest["effects"][1]["id"] = manifest["effects"][0]["id"]
            mp.write_text(json.dumps(manifest), encoding="utf-8")
            errors = validate_effect_catalog(cp, mp)
            self.assertTrue(any("manifest effect IDs must be unique" in e for e in errors))

    def test_rejects_manifest_entries_without_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            cp, mp, _ = self.inputs(Path(tmp))
            manifest = json.loads(mp.read_text(encoding="utf-8"))
            manifest["effects"][0]["id"] = ""
            mp.write_text(json.dumps(manifest), encoding="utf-8")
            errors = validate_effect_catalog(cp, mp)
            self.assertTrue(any("manifest effect must have a nonempty string ID" in e for e in errors))

    def test_rejects_malformed_entries(self):
        with tempfile.TemporaryDirectory() as tmp:
            cp, mp, catalog = self.inputs(Path(tmp))
            catalog["effects"][0] = None
            cp.write_text(json.dumps(catalog), encoding="utf-8")
            self.assertTrue(validate_effect_catalog(cp, mp))


if __name__ == "__main__":
    unittest.main()
