@echo off
cd /d %~dp0\..
IF EXIST venv\Scripts\activate.bat call venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
pip install pre-commit
pre-commit install
echo OK. Hooks pre-commit installes.
