"""Replay a wrong proposal and a correction over real MCP stdio."""
import asyncio
import os
from pathlib import Path
import sys

from mcp import Client, StdioServerParameters


async def main():
    params = StdioServerParameters(command=sys.executable,
        args=[str(Path(__file__).with_name("server.py"))],
        env={"FREECAD_PYTHON": os.environ["FREECAD_PYTHON"]})
    async with Client(params) as client:
        for x in (80, 85):
            holes = [[15, 25, 8], [x, 25, 8]]
            result = await client.call_tool("check_plate", {"holes": holes})
            print(holes, result.content[0].text, flush=True)
            assert result.structured_content["passed"] == (x == 85)


if __name__ == "__main__":
    asyncio.run(main())
