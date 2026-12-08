# The repo tests: this is the truth the gate measures against.
import unittest

import calc


class TestCalc(unittest.TestCase):
    def test_add(self):
        self.assertEqual(calc.add(2, 3), 5)

    def test_sub(self):
        self.assertEqual(calc.sub(5, 3), 2)

    def test_percent_whole_zero(self):
        with self.assertRaises(ZeroDivisionError):
            calc.percent(1, 0)
