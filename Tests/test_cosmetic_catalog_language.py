import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ARABIC_CHARACTERS = re.compile(r"[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]")
OUTFITS_PATH = ROOT / "Cosmetics" / "Outfits" / "outfits.json"
EFFECTS_PATH = ROOT / "Cosmetics" / "Effects" / "effects.json"


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


class CosmeticCatalogLanguageTests(unittest.TestCase):
    def test_outfit_catalog_descriptions_are_english(self):
        catalog = load_json(OUTFITS_PATH)
        self.assertEqual(
            [item["name"] for item in catalog["outfits"]],
            ["Black Edition", "Reverse Edition", "Shadow Edition", "Gray Edition"],
        )
        for outfit in catalog["outfits"]:
            with self.subTest(outfit=outfit.get("id")):
                self.assertEqual(outfit.get("status"), "concept_only")
                brief = outfit.get("visual_brief")
                self.assertIsInstance(brief, str)
                self.assertTrue(brief.strip())
                self.assertIsNone(ARABIC_CHARACTERS.search(brief))

    def test_effect_catalog_descriptions_are_english(self):
        catalog = load_json(EFFECTS_PATH)
        self.assertEqual(
            [item["name"] for item in catalog["effects"]],
            ["Silver Flash", "Light Pulse", "Gray Smoke", "Digital Dissolve", "NWA Crown"],
        )
        for effect in catalog["effects"]:
            with self.subTest(effect=effect.get("id")):
                self.assertEqual(effect.get("status"), "concept_only")
                description = effect.get("description")
                self.assertIsInstance(description, str)
                self.assertTrue(description.strip())
                self.assertIsNone(ARABIC_CHARACTERS.search(description))
                self.assertIs(effect.get("non_graphic"), True)
                self.assertIs(effect.get("must_not_reveal_role"), True)

        self.assertIs(catalog.get("non_graphic"), True)
        self.assertIs(catalog.get("must_not_reveal_role"), True)


if __name__ == "__main__":
    unittest.main()
