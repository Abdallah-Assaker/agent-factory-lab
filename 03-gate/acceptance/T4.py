# تست القبول بتاع T4: النسبة المئوية بترجع 25.0 مش 0.25.
import unittest

from ops.percent import percent


class Acceptance(unittest.TestCase):
    def test_half(self):
        self.assertEqual(percent(50, 200), 25.0)

    def test_quarter(self):
        self.assertEqual(percent(1, 4), 25.0)

    def test_zero_whole_raises(self):
        with self.assertRaises(ZeroDivisionError):
            percent(1, 0)
