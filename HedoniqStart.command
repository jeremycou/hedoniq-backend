#!/bin/zsh
# Double-clique ce fichier pour lancer l'API dans Terminal
PROJECT_DIR="/Users/jeremy/Library/Mobile Documents/com~apple~CloudDocs/hedoniq back/hedoniq-backend"
osascript -e 'tell application "Terminal" to do script "cd \"'$PROJECT_DIR'\"; source venv/bin/activate 2>/dev/null || python3 -m venv venv && source venv/bin/activate; pip install -r requirements.txt; uvicorn app.main:app --reload"'
