import unittest
from label_layout import overlap, place_dimensions
from sheet import dimension_geometry

class LabelTests(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(overlap((0,0,2,2),(1,1,3,3)),1)
    def test_placements(self):
        points=[(0,0),(200,0),(200,200),(0,200)]
        result=place_dimensions(points,dimension_geometry(points,1),["10 m"]*4,["P1","P2","P3","P4"])
        self.assertEqual(set(result),set(range(4)))
        self.assertTrue(all(item[-1]>=0 for item in result.values()))
