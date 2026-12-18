"""Expose one bounded CAD operation to an MCP client over stdio."""
import json
import os
from pathlib import Path
import subprocess

from mcp.server.mcpserver import MCPServer

server = MCPServer("plate-check")


@server.tool(structured_output=True)
def check_plate(holes: list[list[float]]) -> dict[str, object]:
    """Build and measure a 100x50x6 mm plate. Submit [x,y,diameter] rows from bottom left.
    Drawing requires two 8 mm through-holes at (15,25) and (85,25), ±0.05 mm per field.
    """
    if len(holes) > 8 or any(len(row) != 3 for row in holes):
        return {"passed": False, "issues": ["Use up to eight [x,y,diameter] rows"]}
    proc = subprocess.run(
        [os.environ["FREECAD_PYTHON"], "-B", str(Path(__file__).with_name("geometry.py"))],
        input=json.dumps(holes), text=True, capture_output=True, timeout=30,
        encoding="utf-8", errors="replace", check=True,
    )
    for line in reversed(proc.stdout.splitlines()):
        if line.startswith("REPORT="):
            return json.loads(line[7:])
    raise RuntimeError("FreeCAD returned no report")


if __name__ == "__main__":
    server.run()
