import unittest

import FreeCAD as App
import Part
from geometry import build, evaluate, inspect_plate


class GeometryTests(unittest.TestCase):
    def test_reverse_order(self):
        self.assertTrue(evaluate([[85,25,8],[15,25,8]])["passed"])

    def test_translation_preserves_volume_but_fails(self):
        good = evaluate([[15,25,8],[85,25,8]])
        bad = evaluate([[15,25,8],[80,25,8]])
        self.assertEqual(good["volume_mm3"], bad["volume_mm3"])
        self.assertIn("Hole 2 x", bad["issues"][0])

    def test_tolerance_boundary(self):
        self.assertTrue(evaluate([[15,25,8],[85.05,25,8]])["passed"])
        self.assertFalse(evaluate([[15,25,8],[85.051,25,8]])["passed"])

    def test_wrong_diameter(self):
        self.assertIn("diameter", evaluate([[15,25,7],[85,25,8]])["issues"][0])

    def test_missing_and_extra(self):
        for rows in ([], [[15,25,8]], [[15,25,8],[85,25,8],[50,25,8]]):
            self.assertFalse(evaluate(rows)["passed"])

    def test_blind_hole(self):
        plate = build([[15,25,8]]).cut(Part.makeCylinder(4,3,App.Vector(85,25,0)))
        self.assertFalse(inspect_plate(plate)["passed"])

    def test_invalid_input(self):
        for rows in ([[0,0,8]], [[15,25,-1]], [[15,25]], [[15,25,float("nan")]], [[1,2,3]]*9):
            with self.assertRaises(ValueError):
                build(rows)


if __name__ == "__main__":
    unittest.main()
