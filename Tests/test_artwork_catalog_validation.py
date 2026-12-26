import json
import tempfile
import unittest
from pathlib import Path

from Tools.validate_artwork import validate_outfit_catalog


class OutfitCatalogValidationTests(unittest.TestCase):
    def write_inputs(self, directory: Path, *, catalog_override=None):
        catalog = {
            "outfits": [
                {"id": f"NWA_OUTFIT_00{i}", "name": name, "status": "concept_only", "folder": f"Edition{i}"}
                for i, name in enumerate(
                    ("Black Edition", "Reverse Edition", "Shadow Edition", "Gray Edition"), 1
                )
            ],
            "role_visibility_rule": (
                "All outfits are available to all roles; no role-specific visual distinction."
            ),
        }
        manifest = {
            "outfits": [
                {"id": f"NWA_OUTFIT_00{i}", "name": name}
                for i, name in enumerate(
                    ("Black Edition", "Reverse Edition", "Shadow Edition", "Gray Edition"), 1
                )
            ]
        }
        if catalog_override:
            catalog_override(catalog)
        catalog_path = directory / "outfits.json"
        manifest_path = directory / "asset-manifest.json"
        catalog_path.write_text(json.dumps(catalog), encoding="utf-8")
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        return catalog_path, manifest_path

    def test_accepts_four_matching_role_neutral_concepts(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = self.write_inputs(Path(tmp))
            self.assertEqual(validate_outfit_catalog(*paths), [])

    def test_rejects_duplicate_folders_case_insensitively(self):
        def mutate(catalog):
            catalog["outfits"][1]["folder"] = catalog["outfits"][0]["folder"].lower()
        with tempfile.TemporaryDirectory() as tmp:
            paths = self.write_inputs(Path(tmp), catalog_override=mutate)
            self.assertTrue(any("unique, ignoring case" in e for e in validate_outfit_catalog(*paths)))

    def test_rejects_invalid_folder_names(self):
        for folder in ("", "../Other", "with space", None):
            with self.subTest(folder=folder):
                def mutate(catalog):
                    catalog["outfits"][0]["folder"] = folder
                with tempfile.TemporaryDirectory() as tmp:
                    paths = self.write_inputs(Path(tmp), catalog_override=mutate)
                    self.assertTrue(any("alphanumeric" in e for e in validate_outfit_catalog(*paths)))

    def test_rejects_duplicate_ids(self):
        def mutate(catalog):
            catalog["outfits"][1]["id"] = catalog["outfits"][0]["id"]
        with tempfile.TemporaryDirectory() as tmp:
            paths = self.write_inputs(Path(tmp), catalog_override=mutate)
            self.assertTrue(any("unique" in e for e in validate_outfit_catalog(*paths)))

    def test_rejects_catalog_manifest_mismatch(self):
        def mutate(catalog):
            catalog["outfits"][0]["name"] = "Unexpected Name"
        with tempfile.TemporaryDirectory() as tmp:
            paths = self.write_inputs(Path(tmp), catalog_override=mutate)
            self.assertTrue(any("differs" in e for e in validate_outfit_catalog(*paths)))

    def test_rejects_non_role_neutral_catalog(self):
        def mutate(catalog):
            catalog["role_visibility_rule"] = "Role-specific outfits"
        with tempfile.TemporaryDirectory() as tmp:
            paths = self.write_inputs(Path(tmp), catalog_override=mutate)
            self.assertTrue(any("role-neutral" in e for e in validate_outfit_catalog(*paths)))

    def test_rejects_premature_ready_status(self):
        def mutate(catalog):
            catalog["outfits"][0]["status"] = "ready"
        with tempfile.TemporaryDirectory() as tmp:
            paths = self.write_inputs(Path(tmp), catalog_override=mutate)
            self.assertTrue(any("concept_only" in e for e in validate_outfit_catalog(*paths)))


    def test_malformed_catalog_and_manifest_shapes_return_validation_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            catalog_path, manifest_path = self.write_inputs(Path(tmp))
            original_catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
            original_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

            malformed_cases = [
                ([], original_manifest),
                ({**original_catalog, "outfits": {}}, original_manifest),
                ({**original_catalog, "outfits": [None]}, original_manifest),
                ({**original_catalog, "outfits": [{**original_catalog["outfits"][0], "id": []}] + original_catalog["outfits"][1:]}, original_manifest),
                (original_catalog, []),
                (original_catalog, {**original_manifest, "outfits": {}}),
                (original_catalog, {**original_manifest, "outfits": [None]}),
                (original_catalog, {**original_manifest, "outfits": [{**original_manifest["outfits"][0], "id": []}] + original_manifest["outfits"][1:]}),
            ]

            for catalog, manifest in malformed_cases:
                with self.subTest(catalog=catalog, manifest=manifest):
                    catalog_path.write_text(json.dumps(catalog), encoding="utf-8")
                    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
                    errors = validate_outfit_catalog(catalog_path, manifest_path)
                    self.assertTrue(errors, "malformed catalog data should fail validation")
                    self.assertTrue(all(isinstance(error, str) for error in errors))


if __name__ == "__main__":
    unittest.main()
