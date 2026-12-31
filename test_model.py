import unittest, tempfile
from pathlib import Path
from model import Project, Vertex, calculate, sample, gms
from documents import plan, memorial

class Tests(unittest.TestCase):
    def test_square(self):
        p=Project(vertices=[Vertex(str(i),x,y) for i,(x,y) in enumerate([(0,0),(10,0),(10,10),(0,10)])])
        a,per,s=calculate(p)
        self.assertEqual((a,per),(100,40))
        self.assertEqual([v["angle"] for v in s],[90,0,270,180])
    def test_crossing(self):
        p=Project(vertices=[Vertex(str(i),x,y) for i,(x,y) in enumerate([(0,0),(10,10),(0,10),(10,0)])])
        with self.assertRaises(ValueError):
            calculate(p)
    def test_rounding(self):
        self.assertEqual(gms(359.999999),"000°00'00″")
    def test_documents(self):
        with tempfile.TemporaryDirectory() as d:
            p=sample()
            p.save(Path(d)/"project.json")
            self.assertEqual(Project.load(Path(d)/"project.json"),p)
            for fn,name in [(plan,"plan.pdf"),(memorial,"memorial.pdf")]:
                path=Path(d)/name
                fn(p,path)
                self.assertTrue(path.read_bytes().startswith(b"%PDF"))
if __name__=="__main__":
    unittest.main()
