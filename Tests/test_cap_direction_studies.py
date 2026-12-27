"""Structural checks for the provisional cap direction study, not runtime art."""
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHEET = ROOT / "Artwork/Concepts/Headwear/nwa-cap-direction-studies.svg"
NS = {"s": "http://www.w3.org/2000/svg"}
VIEWS = ("main", "back", "left-main", "left-back", "climb", "floor",
         "left-climb", "left-floor")


class CapDirectionStudyTests(unittest.TestCase):
    def test_all_named_studies_present_once(self):
        root = ET.parse(SHEET).getroot()
        labels = [node.text for node in root.findall(".//s:text", NS)
                  if node.text and " · " in node.text]
        expected = [f"{cap} · {view}" for cap in ("Gray jersey", "Black streetwear")
                    for view in VIEWS]
        self.assertCountEqual(labels, expected)

    def test_self_contained_concept(self):
        root = ET.parse(SHEET).getroot()
        self.assertIn("concept-only", root.find("s:desc", NS).text.lower())
        for node in root.iter():
            for key, value in node.attrib.items():
                if key.endswith("href"):
                    self.assertTrue(value.startswith("#"), value)

    def test_runtime_template_still_blocked(self):
        template = (ROOT / "Examples/FungleAPI/NWAHats.cs.template").read_text()
        self.assertIn("#error", template)
        self.assertIn("PixelsPerUnitToConfirm = 0f", template)

    def test_gray_backwards_wear_guide_documents_both_required_angles(self):
        guide = ROOT / "Artwork/Concepts/Headwear/gray-cap-backwards-wear-guide.svg"
        root = ET.parse(guide).getroot()
        title = root.find("s:title", NS)
        desc = root.find("s:desc", NS)
        self.assertIn("Backwards Wear Guide", title.text)
        self.assertIn("rear opening", desc.text.lower())
        self.assertIn("adjustment strap", desc.text.lower())
        self.assertIn("brim points behind", desc.text.lower())
        self.assertIn("front crown panel", desc.text.lower())
        labels = [node.text for node in root.findall(".//s:text", NS) if node.text]
        self.assertTrue(any("CREWMATE FACING VIEWER" in label for label in labels))
        self.assertTrue(any("CREWMATE FACING AWAY" in label for label in labels))
        self.assertTrue(any("not a transparent runtime sprite" in label.lower() for label in labels))


if __name__ == "__main__":
    unittest.main()
