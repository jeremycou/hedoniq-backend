#!/usr/bin/env bash
set -e
cd "$(dirname "$0")/.."
python3 -m pip install --upgrade pip
if [ -f venv/bin/activate ]; then source venv/bin/activate; fi
pip install -r requirements-dev.txt
pip install pre-commit
pre-commit install
echo "OK. Hooks pré-commit installés."
