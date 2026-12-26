import unittest
from html.parser import HTMLParser
from pathlib import Path


PREVIEW = Path(__file__).resolve().parents[1] / "Artwork" / "preview.html"


class DocumentLanguageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.html_attrs = None

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "html":
            self.html_attrs = dict(attrs)


class ArtworkPreviewLanguageTests(unittest.TestCase):
    def test_gallery_declares_english_left_to_right_document(self):
        parser = DocumentLanguageParser()
        parser.feed(PREVIEW.read_text(encoding="utf-8"))
        parser.close()

        self.assertIsNotNone(parser.html_attrs, "preview must declare an html root")
        self.assertEqual(parser.html_attrs.get("lang"), "en")
        self.assertEqual(parser.html_attrs.get("dir"), "ltr")

    def test_gallery_title_and_sections_remain_english(self):
        source = PREVIEW.read_text(encoding="utf-8")
        self.assertIn("<title>NWA Arabic | Artwork Preview</title>", source)
        self.assertIn('<h2 id="outfits">Outfits | 4</h2>', source)
        self.assertIn('<h2 id="effects">Effects | 5</h2>', source)
        self.assertIn("This page is for visual preview only.", source)


if __name__ == "__main__":
    unittest.main()
