#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."
if command -v git >/dev/null 2>&1; then
  git config core.hooksPath .githooks || true
fi
if [ ! -f ".githooks/pre-push" ]; then
  mkdir -p .githooks
  cat > .githooks/pre-push <<'H'
#!/usr/bin/env bash
b="$(git rev-parse --abbrev-ref HEAD)"
if [ "$b" = "main" ]; then
  echo "Push to 'main' blocked. Create a branch and open a PR."
  exit 1
fi
exit 0
H
  chmod +x .githooks/pre-push
fi
if [ ! -d "venv" ]; then
  python3 -m venv venv
fi
./venv/bin/python -m pip install --upgrade pip
./venv/bin/pip install -r requirements.txt
echo "Setup OK. Pour démarrer: ./start.sh"
command -v osascript >/dev/null 2>&1 && osascript -e 'display notification "Setup terminé" with title "Hedoniq"'
