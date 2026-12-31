import unittest
import tempfile
from pathlib import Path
from model import sample, Project
from sheet_blocks import blocks, visible
from documents import plan

class LayerTests(unittest.TestCase):
    def test_hidden_blocks(self):
        p=sample()
        p.layer_visibility={"table":False,"stamp":False,"dimensions":False}
        self.assertFalse(visible(p,"dimensions"))
        self.assertNotIn("table",blocks(p))
        self.assertNotIn("stamp",blocks(p))
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"project.json"
            p.save(path)
            loaded=Project.load(path)
            self.assertEqual(loaded.layer_visibility,p.layer_visibility)
            plan(loaded,Path(folder)/"plan.pdf")
