import unittest
from segment_selection import nearest_segment

class SegmentSelectionTests(unittest.TestCase):
    def test_edges_and_closure(self):
        points=[(0,0),(100,0),(100,100),(0,100)]
        self.assertEqual(nearest_segment((50,3),points),0)
        self.assertEqual(nearest_segment((2,50),points),3)
        self.assertIsNone(nearest_segment((50,50),points))
    def test_empty(self):
        self.assertIsNone(nearest_segment((0,0),[]))
