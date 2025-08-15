#!/usr/bin/env bash
set -euo pipefail

PID_FILE="/tmp/hedoniq-api.pid"
LOG_FILE="/tmp/hedoniq-api.log"

start() {
  if [[ -f "$PID_FILE" ]] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
    echo "API déjà démarrée (PID $(cat "$PID_FILE"))"
    exit 0
  fi
  lsof -ti :8000 | xargs -r kill || true
  nohup python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000 >"$LOG_FILE" 2>&1 & echo $! >"$PID_FILE"
  sleep 2
  echo "### HEALTH:"
  curl -sS http://127.0.0.1:8000/health || true
  echo
}

stop() {
  if [[ -f "$PID_FILE" ]]; then
    kill "$(cat "$PID_FILE")" 2>/dev/null || true
    rm -f "$PID_FILE"
    echo "API arrêtée."
  else
    echo "Pas de PID, rien à arrêter."
  fi
}

status() {
  if [[ -f "$PID_FILE" ]] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
    echo "API en cours d'exécution (PID $(cat "$PID_FILE"))"
  else
    echo "API arrêtée."
  fi
}

logs() {
  echo "Logs (CTRL+C pour quitter) : $LOG_FILE"
  tail -f "$LOG_FILE"
}

health() {
  curl -sS http://127.0.0.1:8000/health | python3 -m json.tool || true
}

case "${1:-}" in
  start) start ;;
  stop) stop ;;
  status) status ;;
  logs) logs ;;
  health) health ;;
  *) echo "Usage: $0 {start|stop|status|logs|health}"; exit 1 ;;
esac
