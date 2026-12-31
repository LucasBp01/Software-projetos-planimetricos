import unittest
import tempfile
from pathlib import Path
from model import sample, Project
from sheet_blocks import validate_offsets
from documents import plan

class BlockTests(unittest.TestCase):
    def test_default_and_persistence(self):
        p=sample()
        validate_offsets(p)
        p.sheet_offsets={"stamp":[0,5]}
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"project.json"
            p.save(path)
            loaded=Project.load(path)
            self.assertEqual(loaded.sheet_offsets,p.sheet_offsets)
            plan(loaded,Path(folder)/"plan.pdf")
    def test_overlap(self):
        p=sample()
        p.sheet_offsets={"stamp":[0,200]}
        with self.assertRaises(ValueError):
            validate_offsets(p)
