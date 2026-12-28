import unittest

from meter import usage


class Special(unittest.TestCase):
    def test_meter_rolls_over(self):
        readings = [
            {"day": 1, "value": 9990, "estimated": False},
            {"day": 2, "value": 15, "estimated": False},
        ]
        self.assertEqual(usage(readings, 4), 25)

    def test_estimated_reading_is_ignored(self):
        readings = [
            {"day": 1, "value": 100, "estimated": False},
            {"day": 2, "value": 500, "estimated": True},
            {"day": 3, "value": 130, "estimated": False},
        ]
        self.assertEqual(usage(readings, 4), 30)
