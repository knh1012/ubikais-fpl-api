# UBIKAIS FPL API

[UBIKAIS Departure List / IFR FPL](https://ubikais.fois.go.kr:8030/sysUbikais/biz/fpl/dep)에서  
**편명 + 운항일(YYMMDD)** 로 비행계획서를 찾아  
**AFS Original Message**(ATC 제출용 FPL/IFL 원문)을 반환하는 FastAPI 프록시입니다.

> 공식 Open API가 아니라 웹 UI가 호출하는 `.fois` 엔드포인트를 재사용하는 비공식 클라이언트입니다.  
> 출처(국토교통부 FOIS/UBIKAIS)를 명시하고 과도한 호출을 피하세요.  
> 실제 운항·관제 용도로는 반드시 공식 채널을 재확인하세요.

## 디렉터리 구조

```text
ubikais-fpl-api/
├── README.md
├── requirements.txt
├── LICENSE
├── app/
│   ├── main.py         # FastAPI 라우트
│   ├── config.py
│   ├── models.py
│   ├── flight_id.py    # 편명/날짜 정규화 (IATA→ICAO)
│   ├── client.py       # UBIKAIS HTTP 클라이언트
│   └── service.py
├── examples/
│   └── curl.sh
└── tests/
    └── test_flight_id.py
```

## 업스트림 흐름

1. `GET /sysUbikais/biz/fpl/selectDep.fois`  
   - `srchDate`, `srchDatesh`, `srchAl`, `srchFln`, `srchDep`  
   - → `amsRecPk`, `fpId`, …
2. `GET /sysUbikais/biz/fpl/selectViewFpl.fois?amsRecPk=…`  
   - → `records[].amsOriginal` (**AFS Original Message**)

웹 UI에서는 목록 더블클릭 → `popFplView` 팝업이 같은 데이터를 `#amsOriginal` textarea에 채웁니다.

## 빠른 시작

```bash
cd ubikais-fpl-api
python -m venv .venv

# Windows
.venv\Scripts\activate

pip install -r requirements.txt
uvicorn app.main:app --host 0.0.0.0 --port 8081 --reload
```

OpenAPI: [http://127.0.0.1:8081/docs](http://127.0.0.1:8081/docs)

> 업스트림이 self-signed/사설 인증서를 쓰므로 기본 SSL 검증은 꺼져 있습니다 (`UBIKAIS_VERIFY_SSL=true`로 켤 수 있음).

## API

### `GET /health`

### `GET /v1/fpl/afs-original`

| 파라미터 | 필수 | 설명 |
|----------|------|------|
| `flight` | ✅ | 편명. `KAL327` 또는 `KE327` (IATA는 ICAO로 매핑) |
| `date` | ✅ | `YYMMDD` / `YYYYMMDD` / `YYYY-MM-DD` |
| `origin` | | 출발 ICAO (예: `RKSI`). 생략 시 전 출발지 검색 |

```bash
curl -G "http://127.0.0.1:8081/v1/fpl/afs-original" \
  --data-urlencode "flight=KAL327" \
  --data-urlencode "date=261210" \
  --data-urlencode "origin=RKSI"
```

응답의 `afs_original_message` 가 ATC 제출용 원문입니다.

### `POST /v1/fpl/afs-original`

```bash
curl -X POST "http://127.0.0.1:8081/v1/fpl/afs-original" \
  -H "Content-Type: application/json" \
  -d "{\"flight\":\"KE327\",\"date\":\"261210\",\"origin\":\"RKSI\"}"
```

## 테스트

```bash
pip install pytest
pytest -q
```

## 라이선스 / 고지

- 본 저장소 코드: MIT
- FPL/AFS 데이터 이용 조건: FOIS/UBIKAIS 정책을 따릅니다.
