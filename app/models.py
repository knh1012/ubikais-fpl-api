from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field, field_validator

from app.flight_id import parse_flight_id, parse_yymmdd


class HealthResponse(BaseModel):
    status: str
    app: str
    version: str
    upstream: str


class FlightSummary(BaseModel):
    flight_pk: int | None = None
    flight_id: str
    aircraft_type: str | None = None
    registration: str | None = None
    origin: str | None = None
    destination: str | None = None
    schedule_date: str | None = None
    std: str | None = None
    etd: str | None = None
    atd: str | None = None
    status: str | None = None
    fpl_yn: str | None = None
    ams_rec_pk: int | None = None


class AfsOriginalResponse(BaseModel):
    query: dict[str, Any]
    source: str = "https://ubikais.fois.go.kr:8030/sysUbikais/biz/fpl/dep"
    flight: FlightSummary
    afs_original_message: str = Field(description="AFS Original Message (ATC 제출용 FPL/IFL 원문)")
    raw_records: list[dict[str, Any]] = Field(
        default_factory=list,
        description="selectViewFpl.fois records (amsOriginal 포함)",
    )


class AfsOriginalRequest(BaseModel):
    flight: str = Field(..., description="편명. 예: KAL327, KE327", examples=["KAL327"])
    date: str = Field(..., description="운항일 YYMMDD / YYYYMMDD / YYYY-MM-DD", examples=["261210"])
    origin: str | None = Field(
        default=None,
        description="출발공항 ICAO (선택). 예: RKSI. 비우면 전 출발지로 검색.",
    )

    @field_validator("flight")
    @classmethod
    def validate_flight(cls, value: str) -> str:
        parse_flight_id(value)
        return value.strip()

    @field_validator("date")
    @classmethod
    def validate_date(cls, value: str) -> str:
        parse_yymmdd(value)
        return value.strip()

    @field_validator("origin")
    @classmethod
    def normalize_origin(cls, value: str | None) -> str | None:
        if value is None or not value.strip():
            return None
        return value.strip().upper()
