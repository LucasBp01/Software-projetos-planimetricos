import tempfile
import unittest
from pathlib import Path
import ezdxf
from model import sample
from cad_export import export_dxf

class CadTests(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"terrain.dxf"
            p=sample()
            export_dxf(p,path)
            doc=ezdxf.readfile(path)
            self.assertEqual(doc.units,6)
            poly=list(doc.modelspace().query("LWPOLYLINE"))[0]
            self.assertTrue(poly.closed)
            self.assertAlmostEqual(poly.get_points()[0][0],p.vertices[0].e)
            self.assertEqual(len(doc.modelspace().query("DIMENSION")),len(p.vertices))
            self.assertFalse(doc.audit().errors)
