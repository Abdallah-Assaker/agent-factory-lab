# تست القبول بتاع T1: ده تعريف "صح" للمهمة، والعامل مش مسموح يلمسه.
import unittest

from ops.mul import mul


class Acceptance(unittest.TestCase):
    def test_basic(self):
        self.assertEqual(mul(3, 4), 12)

    def test_negative(self):
        self.assertEqual(mul(-2, 5), -10)

    def test_zero(self):
        self.assertEqual(mul(0, 9), 0)
