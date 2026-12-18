"""Run with FreeCAD's Python. The fixture is independent of the proposed holes."""
import json
import math
from pathlib import Path
import sys
import tempfile

import FreeCAD as App
import Part

# Reference drawing: (x, y, diameter), origin at the lower left. All units mm.
REFERENCE = [(15, 25, 8), (85, 25, 8)]
TOL = 0.05


def build(holes):
    if not isinstance(holes, list) or len(holes) > 8:
        raise ValueError("Expected up to eight holes")
    plate = Part.makeBox(100, 50, 6)
    for row in holes:
        if not isinstance(row, list) or len(row) != 3 or not all(
            type(n) in (float, int) and -200 <= n <= 200 for n in row
        ):
            raise ValueError("Use finite [x, y, diameter] rows in mm")
        x, y, d = row
        if not 1 <= d <= 30 or min(x, 100-x, y, 50-y) < d/2 + 1:
            raise ValueError("Diameter must be 1–30 mm with at least 1 mm edge clearance")
        plate = plate.cut(Part.makeCylinder(d/2, 8, App.Vector(x, y, -1)))
    return plate


def inspect_plate(shape):
    issues, measured = [], []
    if not shape.isValid() or len(shape.Solids) != 1:
        issues.append("Expected one valid solid")
    for face in shape.Faces:
        surface = face.Surface
        if not isinstance(surface, Part.Cylinder):
            continue
        u0, u1, _, _ = face.ParameterRange
        if (abs(u1-u0-2*math.pi) > 1e-5 or abs(surface.Axis.z) < 0.999999
                or abs(face.BoundBox.ZMin) > 1e-5 or abs(face.BoundBox.ZMax-6) > 1e-5):
            issues.append("Incomplete or nonvertical through-hole")
        measured.append([surface.Center.x, surface.Center.y, 2*surface.Radius])
    measured.sort()
    if len(measured) != len(REFERENCE):
        issues.append(f"Expected 2 holes, found {len(measured)}")
    else:
        for i, (actual, expected) in enumerate(zip(measured, REFERENCE), 1):
            for field, a, e in zip(("x", "y", "diameter"), actual, expected):
                if abs(a-e) > TOL + 1e-8:
                    issues.append(f"Hole {i} {field}: expected {e} mm, measured {a:g} mm")
    return {"passed": not issues, "issues": issues,
            "measured_mm": [[round(v, 6) for v in row] for row in measured],
            "volume_mm3": round(shape.Volume, 4)}


def evaluate(holes):
    with tempfile.TemporaryDirectory() as tmp:
        path = str(Path(tmp) / "plate.step")
        build(holes).exportStep(path)
        return inspect_plate(Part.read(path))


if __name__ == "__main__":
    try:
        result = evaluate(json.load(sys.stdin))
    except ValueError as exc:
        result = {"passed": False, "issues": [str(exc)]}
    print("REPORT=" + json.dumps(result))
