import unittest
import tempfile
from pathlib import Path
from model import sample, Project
from documents import memorial_sections, memorial_fingerprint, memorial_stale, memorial

class MemorialEditTests(unittest.TestCase):
    def test_edit_persists_and_expires(self):
        p=sample()
        p.memorial_edit=[{"text":"Texto revisado","heading":False}]
        p.memorial_fingerprint=memorial_fingerprint(p)
        self.assertEqual(memorial_sections(p),[("Texto revisado",False)])
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"project.json"
            p.save(path)
            loaded=Project.load(path)
            self.assertEqual(memorial_sections(loaded),memorial_sections(p))
            memorial(loaded,Path(folder)/"memorial.pdf")
        p.vertices[0].e+=1
        self.assertTrue(memorial_stale(p))
        self.assertNotEqual(memorial_sections(p),[("Texto revisado",False)])
