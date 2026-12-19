import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from pypdf import PdfWriter
from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject
from tools import literature as lit


class LiteratureTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "sample.pdf"
        self.item = {"DOI": "10.1234/Test", "title": ["A & B"],
                     "author": [{"family": "Lee"}], "issued": {"date-parts": [[2025]]},
                     "type": "journal-article", "container-title": ["Example"]}

    def test_pdf(self):
        writer = PdfWriter()
        page = writer.add_blank_page(width=400, height=400)
        font = DictionaryObject({NameObject("/Type"): NameObject("/Font"),
                                 NameObject("/Subtype"): NameObject("/Type1"),
                                 NameObject("/BaseFont"): NameObject("/Helvetica")})
        page["/Resources"][NameObject("/Font")] = DictionaryObject({NameObject("/F"): font})
        stream = DecodedStreamObject()
        stream.set_data(b"BT /F 12 Tf 20 350 Td (Abstract) Tj 0 -20 Td (10.1234/Test) Tj "
                        b"0 -20 Td (References) Tj 0 -20 Td (10.1234/Other.) Tj ET")
        page[NameObject("/Contents")] = stream
        writer.add_blank_page(width=400, height=400)
        writer.write(str(self.path))
        report = lit.analyze(self.path)
        self.assertEqual(report["empty_pages"], [2])
        self.assertEqual(report["sections"][0]["heading"], "abstract")
        self.assertFalse(report["doi_candidates"]["10.1234/test"]["in_references"])
        self.assertTrue(report["doi_candidates"]["10.1234/other"]["in_references"])

    def test_blank(self):
        writer = PdfWriter()
        writer.add_blank_page(width=400, height=400)
        writer.write(str(self.path))
        with self.assertRaisesRegex(ValueError, "OCR"):
            lit.analyze(self.path)

    def test_mismatch(self):
        with self.assertRaisesRegex(ValueError, "mismatch"):
            lit.bibtex("10.1234/other", self.item)

    @patch("builtins.print")
    @patch("builtins.input", side_effect=["no", "yes", "yes"])
    @patch("tools.literature.get")
    def test_review_and_duplicate(self, lookup, prompt, output):
        lookup.return_value = {"message": self.item}
        path = self.path.with_suffix(".bib")
        path.write_text("% existing")
        lit.import_reference("10.1234/test", path)
        self.assertEqual(path.read_text(), "% existing")
        lit.import_reference("https://doi.org/10.1234/Test", path)
        before = path.read_text()
        self.assertIn(r"A \& B", before)
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            lit.import_reference("10.1234/test", path)
        self.assertEqual(path.read_text(), before)
