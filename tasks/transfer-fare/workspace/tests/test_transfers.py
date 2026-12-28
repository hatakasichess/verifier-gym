import unittest

from fare import total_fare


class Transfers(unittest.TestCase):
    def test_window_starts_at_the_full_price_ride(self):
        rides = [{"line": "A", "minute": 0}, {"line": "B", "minute": 40}, {"line": "C", "minute": 80}]
        self.assertEqual(total_fare(rides), 4800)

    def test_third_transfer_is_not_allowed(self):
        rides = [
            {"line": "A", "minute": 0},
            {"line": "B", "minute": 10},
            {"line": "C", "minute": 20},
            {"line": "D", "minute": 30},
        ]
        self.assertEqual(total_fare(rides), 5600)

    def test_same_line_is_not_a_transfer(self):
        self.assertEqual(total_fare([{"line": "A", "minute": 0}, {"line": "A", "minute": 10}]), 4000)
