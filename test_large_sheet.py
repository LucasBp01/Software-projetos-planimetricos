import unittest
from layout import SHEETS, sheet_factor, table_top_mm
from model import sample
from sheet_blocks import blocks, validate_offsets

class LargeSheetTests(unittest.TestCase):
    def test_proportional_layout(self):
        p=sample()
        for sheet,(w,h) in SHEETS.items():
            p.sheet_size=sheet
            f=sheet_factor(sheet)
            self.assertGreater(f,0)
            boxes=validate_offsets(p)
            self.assertTrue(boxes)
            table=blocks(p)["table"]
            self.assertGreater(table[1],blocks(p)["stamp"][1]+blocks(p)["stamp"][3])
            self.assertLess(table_top_mm(sheet,False,6),h)
