#!/usr/bin/env bash
set -euo pipefail

API="http://127.0.0.1:8000"

echo "==> Health"
curl -sS "$API/health" | python3 -m json.tool

echo "==> Login demo1"
TOKEN="$(curl -sS -X POST "$API/auth/login" -H 'Content-Type: application/json' \
  --data '{"email":"demo1@example.com","password":"demo1234!"}' \
  | python3 -c 'import sys,json; print(json.load(sys.stdin).get("access_token",""))')"
if [[ -z "$TOKEN" ]]; then echo "Token vide ❌"; exit 1; fi
echo "Token OK: ${TOKEN:0:16}..."

echo "==> Créer un post"
POST_JSON="$(curl -sS -L -X POST "$API/posts" -H "Authorization: Bearer $TOKEN" -F 'content=Ping smoke 🟢')"
echo "$POST_JSON" | python3 -m json.tool
POST_ID="$(echo "$POST_JSON" | python3 -c 'import sys,json; print(json.load(sys.stdin)["id"])')"
echo "POST_ID=$POST_ID"

echo "==> Feed"
curl -sS -H "Authorization: Bearer $TOKEN" "$API/posts/feed?offset=0&limit=3" | python3 -m json.tool

echo "==> Like + count"
curl -sS -X POST "$API/posts/${POST_ID}/like" -H "Authorization: Bearer $TOKEN" | python3 -m json.tool
curl -sS "$API/posts/${POST_ID}/likes/count" -H "Authorization: Bearer $TOKEN" | python3 -m json.tool

echo "==> Bookmark + count"
curl -sS -X POST "$API/posts/${POST_ID}/bookmark" -H "Authorization: Bearer $TOKEN" | python3 -m json.tool
curl -sS "$API/posts/${POST_ID}/bookmarks/count" -H "Authorization: Bearer $TOKEN" | python3 -m json.tool

echo "==> Comment + list"
curl -sS -X POST "$API/posts/${POST_ID}/comments" -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" \
  --data '{"content":"Smoke ok"}' | python3 -m json.tool
curl -sS "$API/posts/${POST_ID}/comments" -H "Authorization: Bearer $TOKEN" | python3 -m json.tool

echo "Smoke test ✅"
