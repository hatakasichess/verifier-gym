import unittest

from fare import total_fare


class SimpleTrips(unittest.TestCase):
    def test_no_rides(self):
        self.assertEqual(total_fare([]), 0)

    def test_one_ride(self):
        self.assertEqual(total_fare([{"line": "A", "minute": 5}]), 2000)

    def test_two_rides_far_apart(self):
        self.assertEqual(total_fare([{"line": "A", "minute": 0}, {"line": "B", "minute": 200}]), 4000)

    def test_one_transfer(self):
        self.assertEqual(total_fare([{"line": "A", "minute": 0}, {"line": "B", "minute": 20}]), 2800)
