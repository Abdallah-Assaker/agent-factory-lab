# The acceptance test for T3: clamp keeps a number between two limits.
import unittest

from ops.clamp import clamp


class Acceptance(unittest.TestCase):
    def test_inside(self):
        self.assertEqual(clamp(5, 0, 10), 5)

    def test_below(self):
        self.assertEqual(clamp(-3, 0, 10), 0)

    def test_above(self):
        self.assertEqual(clamp(99, 0, 10), 10)
