import unittest

from meter import usage


class Simple(unittest.TestCase):
    def test_no_readings(self):
        self.assertEqual(usage([], 4), 0)

    def test_two_readings(self):
        readings = [
            {"day": 1, "value": 100, "estimated": False},
            {"day": 2, "value": 150, "estimated": False},
        ]
        self.assertEqual(usage(readings, 4), 50)
