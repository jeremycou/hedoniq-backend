#!/bin/zsh
# === Hedoniq backend start (one click) ===
PROJECT_DIR="/Users/jeremy/Library/Mobile Documents/com~apple~CloudDocs/hedoniq back/hedoniq-backend"

echo "➡️  Ouverture du projet: $PROJECT_DIR"
cd "$PROJECT_DIR" || { echo "❌ Dossier introuvable"; exit 1; }

# Crée l'environnement virtuel si absent
if [ ! -d "venv" ]; then
  echo "🧩 Création de l'environnement virtuel..."
  python3 -m venv venv || { echo "❌ Echec venv"; exit 1; }
fi

echo "🔌 Activation du venv"
source venv/bin/activate

# Installer dépendances si requirements.txt présent
if [ -f "requirements.txt" ]; then
  echo "📦 Installation des dépendances..."
  pip install -r requirements.txt
fi

# Crée .env si absent (depuis .env.example)
if [ ! -f ".env" ] && [ -f ".env.example" ]; then
  echo "📝 Création du fichier .env depuis .env.example"
  cp .env.example .env
fi

# Crée les tables SQLA au besoin
python - <<'PY'
from app.database import engine, Base
Base.metadata.create_all(bind=engine)
print("✅ Tables OK")
PY

echo "🚀 Lancement Uvicorn (http://127.0.0.1:8000)"
uvicorn app.main:app --reload
