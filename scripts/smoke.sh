#!/usr/bin/env bash
set -euo pipefail

BASE="${BASE:-http://127.0.0.1:8000}"
EMAIL="demo$(date +%s)@example.com"
PASS="hedoniq123!"
JSON=$(printf '{"email":"%s","password":"%s"}' "$EMAIL" "$PASS")

command -v jq >/dev/null || { echo "❌ jq manquant (brew install jq)"; exit 1; }
code=$(curl -s -o /dev/null -w "%{http_code}" "$BASE/health" || true)
[ "$code" = "200" ] || { echo "❌ API pas dispo sur $BASE (code $code)."; exit 1; }

echo "➡️  BASE=$BASE"
echo "➡️  EMAIL=$EMAIL"

# Signup (idempotent)
curl -s -o /dev/null -w "signup:%{http_code}\n" \
  -H 'Content-Type: application/json' -d "$JSON" \
  "$BASE/auth/signup" || true

# Login → token
RAW=$(curl -s -H 'Content-Type: application/json' -d "$JSON" "$BASE/auth/login" || true)
echo "login:"; echo "$RAW" | jq . || echo "$RAW"
TOKEN=$(echo "$RAW" | jq -r '.access_token // .token // .jwt // .accessToken // empty')
[ -n "$TOKEN" ] || { echo "❌ Pas de token reçu."; exit 1; }

auth() { curl -s -H "Authorization: Bearer $TOKEN" "$@"; }

# Compteurs publics
echo "—— counts (public) ——"
curl -s "$BASE/posts/1/likes/count" | jq .
curl -s "$BASE/posts/1/bookmarks/count" | jq .

# Actions protégées
echo "—— toggle like (auth) ——"
auth -X POST "$BASE/posts/1/like" | jq .

echo "—— toggle bookmark (auth) ——"
auth -X POST "$BASE/posts/1/bookmark" | jq .

# États
echo "—— states (auth) ——"
auth "$BASE/posts/1/is_liked" | jq .
auth "$BASE/posts/1/is_bookmarked" | jq .
