import pytest

from app.flight_id import parse_flight_id, parse_yymmdd


def test_parse_icao_flight():
    p = parse_flight_id("KAL327")
    assert p.airline == "KAL"
    assert p.number == "327"
    assert p.normalized == "KAL327"


def test_parse_iata_flight_maps_to_icao():
    p = parse_flight_id("KE327")
    assert p.airline == "KAL"
    assert p.number == "327"


def test_parse_with_leading_zeros():
    p = parse_flight_id("KE-0327")
    assert p.airline == "KAL"
    assert p.number == "327"


def test_parse_yymmdd():
    d, sh = parse_yymmdd("261210")
    assert d == "2026-12-10"
    assert sh == "20261210"


def test_parse_iso_date():
    d, sh = parse_yymmdd("2026-12-10")
    assert d == "2026-12-10"
    assert sh == "20261210"


def test_invalid_flight():
    with pytest.raises(ValueError):
        parse_flight_id("327")
