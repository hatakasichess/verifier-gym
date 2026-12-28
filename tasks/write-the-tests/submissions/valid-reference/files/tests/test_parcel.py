import unittest

from parcel import price

PRICES = {1: 300, 500: 300, 501: 500, 2000: 500, 2001: 900, 10000: 900}


class Price(unittest.TestCase):
    def test_normal(self):
        for grams, cost in PRICES.items():
            with self.subTest(grams=grams):
                self.assertEqual(price(grams), cost)

    def test_express_adds_half(self):
        for grams, cost in PRICES.items():
            with self.subTest(grams=grams):
                self.assertEqual(price(grams, express=True), cost * 1.5)

    def test_wrong_weight(self):
        for grams in (-1, 0, 10001):
            with self.subTest(grams=grams), self.assertRaises(ValueError):
                price(grams)
