# The acceptance test for T2: div must raise ZeroDivisionError on zero.
import unittest

from ops.div import div


class Acceptance(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(div(10, 4), 2.5)

    def test_zero_raises(self):
        with self.assertRaises(ZeroDivisionError):
            div(1, 0)
