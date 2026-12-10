from __future__ import annotations

import re
from dataclasses import dataclass

# Common IATA -> ICAO designators seen on Korean departure boards.
IATA_TO_ICAO: dict[str, str] = {
    "KE": "KAL",  # Korean Air
    "OZ": "AAR",  # Asiana
    "LJ": "JNA",  # Jin Air
    "TW": "TWB",  # T'way
    "ZE": "ESR",  # Eastar Jet
    "7C": "JJA",  # Jeju Air
    "BX": "ABL",  # Air Busan
    "RS": "ASV",  # Air Seoul
    "4V": "FGW",  # Fly Gangwon (legacy/alias may vary)
    "YP": "APZ",  # Air Premia
    "RF": "ETC",  # placeholder unused
    "JL": "JAL",
    "NH": "ANA",
    "CA": "CCA",
    "MU": "CES",
    "CZ": "CSN",
    "HU": "CHH",
    "SQ": "SIA",
    "TG": "THA",
    "VN": "HVN",
    "CI": "CAL",
    "BR": "EVA",
    "CX": "CPA",
    "UA": "UAL",
    "DL": "DAL",
    "AA": "AAL",
    "LH": "DLH",
    "AF": "AFR",
    "EK": "UAE",
    "QR": "QTR",
    "EY": "ETD",
    "TK": "THY",
}


@dataclass(frozen=True)
class ParsedFlightId:
    airline: str
    number: str
    normalized: str
    input_raw: str


_FLIGHT_RE = re.compile(
    r"^\s*(?P<al>[A-Z]{2}|[A-Z]{3}|[A-Z]\d|\d[A-Z])\s*-?(?P<num>\d{1,4}[A-Z]?)\s*$",
    re.IGNORECASE,
)


def normalize_airline(code: str) -> str:
    code = code.strip().upper()
    if len(code) == 2 or re.fullmatch(r"[A-Z]\d|\d[A-Z]", code):
        return IATA_TO_ICAO.get(code, code)
    return code


def parse_flight_id(flight: str) -> ParsedFlightId:
    """
    Accepts KAL327, KE327, KE-0327, kal 327 etc.
    Returns ICAO airline + numeric part used by UBIKAIS srchAl/srchFln.
    """
    raw = (flight or "").strip().upper().replace(" ", "")
    if not raw:
        raise ValueError("flight is required")

    m = _FLIGHT_RE.match(raw)
    if not m:
        raise ValueError(f"invalid flight id: {flight}")

    airline = normalize_airline(m.group("al"))
    number = m.group("num").lstrip("0") or "0"
    # UBIKAIS search matched '327' without leading zeros for KAL327
    return ParsedFlightId(
        airline=airline,
        number=number,
        normalized=f"{airline}{number}",
        input_raw=flight.strip(),
    )


def parse_yymmdd(value: str) -> tuple[str, str]:
    """
    Accept YYMMDD / YYYYMMDD / YYYY-MM-DD.
    Returns (srchDate YYYY-MM-DD, srchDatesh YYYYMMDD).
    """
    raw = (value or "").strip().replace("-", "").replace("/", "")
    if len(raw) == 6 and raw.isdigit():
        yy = int(raw[0:2])
        year = 2000 + yy if yy < 80 else 1900 + yy
        ymd = f"{year:04d}{raw[2:]}"
    elif len(raw) == 8 and raw.isdigit():
        ymd = raw
    else:
        raise ValueError("date must be YYMMDD, YYYYMMDD, or YYYY-MM-DD")

    year, month, day = int(ymd[0:4]), int(ymd[4:6]), int(ymd[6:8])
    if not (1 <= month <= 12 and 1 <= day <= 31):
        raise ValueError("invalid calendar date")
    return f"{year:04d}-{month:02d}-{day:02d}", ymd
