from mcp.server.fastmcp import FastMCP

from .fodselsnummer import invalid_fodselsnummer
from .license_plate import random_fictive_plate
from .phone import random_fictive_phone

mcp = FastMCP("fictive-sampler-no")


@mcp.tool()
def fictive_phone_number() -> str:
    """Return a Norwegian phone number from Nkom's reserved TV/film range
    (6805 0000 – 6805 9999, BLOKKERT). Safe to use in fiction — never
    assigned to a real subscriber."""
    return random_fictive_phone()


@mcp.tool()
def invalid_fodselsnummer_for(day: int, month: int, year: int, gender: str) -> str:
    """Generate an 11-digit Norwegian fødselsnummer with a real birth date,
    plausible individnummer for the year, correct gender parity (even=F,
    odd=M), but deliberately wrong kontrollsiffer (MOD-11 check fails).

    Args:
        day: 1–31
        month: 1–12
        year: 1854–2039
        gender: 'M' or 'F'
    """
    return invalid_fodselsnummer(day, month, year, gender)


@mcp.tool()
def fictive_license_plate() -> str:
    """Return a Norwegian-format license plate (e.g. 'II 54321') whose
    two-letter prefix is NOT issued by any trafikkstasjon — guaranteed
    not to match a real registration."""
    return random_fictive_plate()
