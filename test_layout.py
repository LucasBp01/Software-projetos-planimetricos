import unittest
from model import Project, Vertex, sample
from layout import SHEETS, resolve, suggest, required_scale

def rectangle(width,height):
    return [Vertex(str(i),x,y) for i,(x,y) in enumerate([(0,0),(width,0),(width,height),(0,height)])]

class LayoutTests(unittest.TestCase):
    def test_small(self):
        self.assertEqual(suggest(sample().vertices)[0],"A3")
    def test_large(self):
        vertices=rectangle(18000,10000)
        sheet,scale=suggest(vertices)
        self.assertNotEqual(sheet,"A3")
        self.assertGreaterEqual(scale,required_scale(vertices,sheet))
    def test_manual(self):
        p=Project(vertices=rectangle(100,80),sheet_size="A2",plan_scale=500)
        self.assertEqual(resolve(p),("A2",500))
        p.plan_scale=1
        with self.assertRaises(ValueError):
            resolve(p)
    def test_formats(self):
        for name in SHEETS:
            p=sample()
            p.sheet_size=name
            self.assertEqual(resolve(p)[0],name)
