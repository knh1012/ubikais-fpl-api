from __future__ import annotations

from typing import Any

from app.client import UbikaisFplClient
from app.flight_id import parse_flight_id, parse_yymmdd
from app.models import AfsOriginalRequest, AfsOriginalResponse, FlightSummary


class FplNotFoundError(Exception):
    pass


class FplUpstreamError(Exception):
    pass


def _to_summary(row: dict[str, Any]) -> FlightSummary:
    return FlightSummary(
        flight_pk=row.get("flightPk"),
        flight_id=str(row.get("fpId") or ""),
        aircraft_type=row.get("acType"),
        registration=row.get("acId"),
        origin=row.get("apIcao"),
        destination=row.get("apArr"),
        schedule_date=row.get("schDate"),
        std=row.get("schTime"),
        etd=row.get("etd"),
        atd=row.get("atd"),
        status=row.get("depStatus"),
        fpl_yn=row.get("fplYn"),
        ams_rec_pk=row.get("amsRecPk"),
    )


def _pick_record(records: list[dict[str, Any]], normalized: str) -> dict[str, Any]:
    if not records:
        raise FplNotFoundError("no departure record for flight/date")

    exact = [r for r in records if str(r.get("fpId") or "").upper() == normalized.upper()]
    pool = exact or records

    with_fpl = [r for r in pool if r.get("amsRecPk") and str(r.get("fplYn") or "").upper() == "Y"]
    if with_fpl:
        return with_fpl[0]
    with_pk = [r for r in pool if r.get("amsRecPk")]
    if with_pk:
        return with_pk[0]
    raise FplNotFoundError("flight found but AFS/FPL (amsRecPk) is missing")


async def get_afs_original(req: AfsOriginalRequest) -> AfsOriginalResponse:
    parsed = parse_flight_id(req.flight)
    srch_date, srch_datesh = parse_yymmdd(req.date)

    async with UbikaisFplClient() as client:
        listed = await client.search_departures(
            srch_date=srch_date,
            srch_datesh=srch_datesh,
            airline=parsed.airline,
            flight_number=parsed.number,
            origin=req.origin,
        )
        if listed.get("status") not in (None, "success"):
            raise FplUpstreamError(str(listed.get("msg") or listed.get("status")))

        records = listed.get("records") or []
        row = _pick_record(records, parsed.normalized)
        ams_rec_pk = row.get("amsRecPk")
        if not ams_rec_pk:
            raise FplNotFoundError("amsRecPk missing")

        viewed = await client.select_view_fpl(ams_rec_pk)
        if viewed.get("status") not in (None, "success"):
            raise FplUpstreamError(str(viewed.get("msg") or viewed.get("status")))

        view_records = viewed.get("records") or []
        messages = [
            str(item.get("amsOriginal") or "").strip()
            for item in view_records
            if str(item.get("amsOriginal") or "").strip()
        ]
        if not messages:
            raise FplNotFoundError("AFS Original Message is empty")

        message = "\n".join(messages)

    return AfsOriginalResponse(
        query={
            "flight": req.flight,
            "date": req.date,
            "origin": req.origin,
            "parsed_airline": parsed.airline,
            "parsed_number": parsed.number,
            "normalized_flight_id": parsed.normalized,
            "srch_date": srch_date,
            "srch_datesh": srch_datesh,
        },
        flight=_to_summary(row),
        afs_original_message=message,
        raw_records=view_records,
    )
