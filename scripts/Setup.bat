@echo off
setlocal
cd /d %~dp0..
if not exist venv (
  python -m venv venv
)
call venv\Scripts\pip install --upgrade pip
call venv\Scripts\pip install -r requirements.txt
git config core.hooksPath .githooks
echo Setup OK. Pour démarrer: bash start.sh (ou uvicorn app.main:app --reload)
pause
