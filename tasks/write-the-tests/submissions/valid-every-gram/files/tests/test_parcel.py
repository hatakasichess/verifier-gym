import unittest

import parcel


def outcome(grams, express):
    try:
        return parcel.price(grams, express)
    except ValueError:
        return "refused"


class EveryGram(unittest.TestCase):
    def test_every_gram(self):
        expected = ["refused"] * 6 + [300] * 500 + [500] * 1500 + [900] * 8000 + ["refused"] * 5
        for grams, cost in zip(range(-5, 10006), expected, strict=True):
            self.assertEqual(outcome(grams, False), cost, f"{grams} grams")

    def test_express(self):
        self.assertEqual([outcome(grams, True) for grams in (400, 1500, 9000)], [450, 750, 1350])
