import unittest
import tempfile
from pathlib import Path
from docx import Document
from model import sample
from word_export import export_memorial_docx

class WordTests(unittest.TestCase):
    def test_export(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"memorial.docx"
            export_memorial_docx(sample(),path)
            doc=Document(path)
            self.assertEqual(doc.paragraphs[0].text,"MEMORIAL DESCRITIVO")
            self.assertTrue(any("LIMITES E CONFRONTAÇÕES" in p.text for p in doc.paragraphs))
