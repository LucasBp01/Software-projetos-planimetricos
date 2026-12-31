import unittest
import tempfile
from pathlib import Path
from table_import import read_vertices

class TableTests(unittest.TestCase):
    def read(self,text):
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/"points.csv"
            path.write_text(text,encoding="utf-8")
            return read_vertices(path)
    def test_semicolon_decimal_comma(self):
        v=self.read("Código;E;N;Confrontante\nP1;208000,25;9635000,5;Estrada\nP2;208010;9635000;A\nP3;208000;9635010;B")
        self.assertEqual(v[0].e,208000.25)
        self.assertEqual(v[0].neighbor,"Estrada")
    def test_tab_and_whitespace(self):
        self.assertEqual(len(self.read("P1 0,5 0\nP2 10 0\nP3 0 10")),3)
        self.assertEqual(len(self.read("P1\t0\t0\nP2\t10\t0\nP3\t0\t10")),3)
    def test_invalid(self):
        with self.assertRaises(ValueError):
            self.read("P1;nan;0\nP2;10;0\nP3;0;10")
