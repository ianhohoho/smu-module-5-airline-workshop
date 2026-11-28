"""Supplied local MCP process. The adapter starts/stops it over stdio."""
from pathlib import Path
from fastmcp import FastMCP
from business import Airline
mcp=FastMCP('Fictional airline inventory')

@mcp.tool
def search_flights(day: str = 'Sunday') -> list[dict]:
    """Return simulated Singapore–Tokyo flights with seats on the requested day."""
    return Airline(Path(__file__).parent).search(day)

if __name__=='__main__':
    mcp.run(transport='stdio',show_banner=False)
