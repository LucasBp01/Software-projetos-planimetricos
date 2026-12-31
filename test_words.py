import unittest
from words import integer_words, distance_words, area_words

class WordsTests(unittest.TestCase):
    def test_integers(self):
        self.assertEqual(integer_words(100),"cem")
        self.assertEqual(integer_words(101),"cento e um")
        self.assertEqual(integer_words(2201),"dois mil duzentos e um")
        self.assertEqual(integer_words(1000000),"um milhão")
    def test_measures(self):
        self.assertEqual(distance_words(22.84),"vinte e dois metros e oitenta e quatro centímetros")
        self.assertEqual(distance_words(0),"zero metros")
        self.assertEqual(distance_words(1.999),"dois metros")
        self.assertEqual(area_words(1.01),"um metro quadrado e um centésimo de metro quadrado")
