# CAD geometry checks for AI tool calls

Moving a hole by 5 mm leaves the volume unchanged. Both plates below are valid solids. Only one matches the drawing.

![Measured top views of the failed and corrected plate](comparison.png)

[Watch the 12-second comparison](demo.mp4)

I built this small example to show how I check AI-assisted CAD work. In a SolidWorks project, a client kept retrying a model because the geometry came out wrong. I broke the workflow into reusable operations and added checks. This public example uses a synthetic part and FreeCAD so the check can run without a SolidWorks license.

## What runs

1. A Python MCP client calls `check_plate` with hole locations and diameters in millimetres.
2. A separate FreeCAD process cuts the holes, writes a temporary STEP file and reads it back.
3. The checker measures cylindrical faces against a fixed drawing. The caller cannot supply the acceptance criteria.
4. The client prints the failure and replays a corrected call. Both proposals are scripted. No model or API key is required.

| Second hole X | Volume (mm³) | Result |
| --- | ---: | --- |
| 80 mm | 29396.8142 | Fail — expected 85 mm |
| 85 mm | 29396.8142 | Pass |

## Run locally

Tested on Windows with Python 3.12, MCP 2.3.0 and FreeCAD 1.1.1. Use a regular Python environment for MCP and the Python executable bundled with FreeCAD for geometry.

~~~powershell
python -m pip install -r requirements.txt
$env:FREECAD_PYTHON = 'C:/Program Files/FreeCAD 1.1/bin/python.exe'
python demo.py
& $env:FREECAD_PYTHON -B test_geometry.py
~~~

To use an MCP host, launch the absolute path to `server.py` with the Python interpreter that has MCP installed. Pass the same FREECAD_PYTHON variable to that process. The stdio server exposes one tool. Example arguments:

~~~json
{"holes": [[15, 25, 8], [80, 25, 8]]}
~~~

## Scope

The fixture is a 100 × 50 × 6 mm plate. Hole coordinates start at the lower left. Each X, Y and diameter has a tolerance of ±0.05 mm. The checker expects two complete vertical through-holes, each represented by one cylindrical face. Other CAD exporters may split faces differently.

This checks the controlled plate generator only. It does not certify arbitrary STEP files, manufacturability or GD&T compliance. The tests cover hole count, ordering, diameter, position, tolerance limits, blind holes and invalid input. No customer drawings or production source files are included.

