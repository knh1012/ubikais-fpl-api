#!/usr/bin/env bash
BASE="${BASE_URL:-http://127.0.0.1:8081}"

echo "== health =="
curl -sS "$BASE/health" | python -m json.tool

echo
echo "== GET AFS Original (KAL327 / 261210) =="
curl -sS -G "$BASE/v1/fpl/afs-original" \
  --data-urlencode "flight=KAL327" \
  --data-urlencode "date=261210" \
  --data-urlencode "origin=RKSI" \
  | python -m json.tool

echo
echo "== POST AFS Original (KE327 IATA) =="
curl -sS -X POST "$BASE/v1/fpl/afs-original" \
  -H "Content-Type: application/json" \
  -d '{"flight":"KE327","date":"261210","origin":"RKSI"}' \
  | python -m json.tool