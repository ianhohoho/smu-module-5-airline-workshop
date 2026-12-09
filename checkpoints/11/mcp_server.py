"""Supplied local MCP process. The adapter starts/stops it over stdio."""
from pathlib import Path
from fastmcp import FastMCP
from business import Airline
mcp=FastMCP('Fictional airline inventory')

@mcp.tool
def search_flights(day: str = 'Sunday') -> list[dict]:
    """Return simulated Singapore–Tokyo flights with seats on the requested day."""
    return Airline(Path(__file__).parent).search(day)

@mcp.tool
def get_seat_map(flight_id: str) -> dict:
    """Read available seats in the fictional map. This never reserves a seat."""
    if flight_id!='SQ-DEMO-21':return {'error':'Seat map unavailable for this flight.'}
    seats=[{'seat':'18A','position':'window','available':True},
           {'seat':'18B','position':'middle','available':False},
           {'seat':'18C','position':'aisle','available':True}]
    return {'flight_id':flight_id,'seats':[s for s in seats if s['available']]}

if __name__=='__main__':
    mcp.run(transport='stdio',show_banner=False)
