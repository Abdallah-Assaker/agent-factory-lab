# The acceptance test for T1: this is what "correct" means for that task, and the worker may not touch it.
import unittest

from ops.mul import mul


class Acceptance(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(mul(3, 4), 12)

    def test_negative(self):
        self.assertEqual(mul(-2, 5), -10)

    def test_zero(self):
        self.assertEqual(mul(0, 9), 0)
