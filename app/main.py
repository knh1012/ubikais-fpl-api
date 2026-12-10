from __future__ import annotations

from typing import Annotated

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from app import __version__
from app.config import settings
from app.models import AfsOriginalRequest, AfsOriginalResponse, HealthResponse
from app.service import FplNotFoundError, FplUpstreamError, get_afs_original

app = FastAPI(
    title=settings.app_name,
    version=__version__,
    description=(
        "UBIKAIS Departure List(https://ubikais.fois.go.kr:8030/sysUbikais/biz/fpl/dep)에서 "
        "편명·날짜로 비행계획서를 찾아 AFS Original Message(ATC 제출용 FPL/IFL 원문)을 반환합니다."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health", response_model=HealthResponse, tags=["system"])
async def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        app=settings.app_name,
        version=__version__,
        upstream=settings.ubikais_base_url,
    )


@app.get("/v1/fpl/afs-original", response_model=AfsOriginalResponse, tags=["fpl"])
async def get_afs_original_message(
    flight: Annotated[str, Query(examples=["KAL327"], description="편명 (KAL327 또는 KE327)")],
    date: Annotated[str, Query(examples=["261210"], description="운항일 YYMMDD/YYYYMMDD/YYYY-MM-DD")],
    origin: Annotated[str | None, Query(description="출발 ICAO (선택, 예: RKSI)")] = None,
) -> AfsOriginalResponse:
    """편명 + 날짜로 AFS Original Message 원문을 반환합니다."""
    try:
        req = AfsOriginalRequest(flight=flight, date=date, origin=origin)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    try:
        return await get_afs_original(req)
    except FplNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except FplUpstreamError as exc:
        raise HTTPException(status_code=502, detail=f"upstream error: {exc}") from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=f"upstream error: {exc}") from exc


@app.post("/v1/fpl/afs-original", response_model=AfsOriginalResponse, tags=["fpl"])
async def post_afs_original_message(body: AfsOriginalRequest) -> AfsOriginalResponse:
    """GET 과 동일. JSON body 로 조회합니다."""
    try:
        return await get_afs_original(body)
    except FplNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except FplUpstreamError as exc:
        raise HTTPException(status_code=502, detail=f"upstream error: {exc}") from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=f"upstream error: {exc}") from exc
