from __future__ import annotations

from typing import Any

import httpx

from app.config import settings


class UbikaisFplClient:
    """
    UBIKAIS Departure List / FPL View 업스트림 클라이언트.

    1) selectDep.fois 로 편명·날짜 검색 → amsRecPk
    2) selectViewFpl.fois 로 AFS Original Message(amsOriginal) 조회
    """

    def __init__(
        self,
        base_url: str | None = None,
        timeout: float | None = None,
        client: httpx.AsyncClient | None = None,
    ) -> None:
        self.base_url = (base_url or settings.ubikais_base_url).rstrip("/")
        self.timeout = timeout if timeout is not None else settings.ubikais_timeout_seconds
        self._client = client
        self._owns_client = client is None

    async def __aenter__(self) -> UbikaisFplClient:
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                timeout=self.timeout,
                verify=settings.ubikais_verify_ssl,
                headers={
                    "User-Agent": settings.ubikais_user_agent,
                    "Referer": settings.ubikais_referer,
                    "Accept": "application/json, text/javascript, */*; q=0.01",
                },
                follow_redirects=True,
            )
        return self

    async def __aexit__(self, *exc: object) -> None:
        if self._owns_client and self._client is not None:
            await self._client.aclose()
            self._client = None

    def _require(self) -> httpx.AsyncClient:
        if self._client is None:
            raise RuntimeError("Client is not started. Use `async with UbikaisFplClient()`.")
        return self._client

    async def search_departures(
        self,
        *,
        srch_date: str,
        srch_datesh: str,
        airline: str,
        flight_number: str,
        origin: str | None = None,
        destination: str | None = None,
        limit: int = 100,
    ) -> dict[str, Any]:
        client = self._require()
        params = {
            "downloadYn": "1",
            "srchDate": srch_date,
            "srchDatesh": srch_datesh,
            "srchAl": airline,
            "srchFln": flight_number,
            "srchDep": origin or "",
            "srchArr": destination or "",
            "cmd": "get-records",
            "limit": str(limit),
            "offset": "0",
        }
        response = await client.get(settings.ubikais_list_path, params=params)
        response.raise_for_status()
        return response.json()

    async def select_view_fpl(self, ams_rec_pk: int | str) -> dict[str, Any]:
        client = self._require()
        response = await client.get(
            settings.ubikais_view_path,
            params={"amsRecPk": str(ams_rec_pk)},
        )
        response.raise_for_status()
        return response.json()
