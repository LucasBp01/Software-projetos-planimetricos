import unittest
from model import sample
from topography import inspect_project, format_report

class TopographyTests(unittest.TestCase):
    def test_comparison(self):
        report=inspect_project(sample())
        self.assertEqual(report["epsg"],31984)
        self.assertEqual(len(report["rows"]),6)
        self.assertGreater(report["area_geod"],0)
        self.assertLess(abs(report["per_grid"]-report["per_geod"]),1)
        self.assertTrue(all(0<=r["geod_azimuth"]<360 for r in report["rows"]))
        self.assertIn("Converg",format_report(report))
    def test_invalid_zone(self):
        p=sample()
        p.zone=0
        with self.assertRaises(ValueError):
            inspect_project(p)
