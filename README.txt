# Hedoniq Backend – Bundle

## Installation rapide

```bash
cd "/Users/jeremy/Library/Mobile Documents/com~apple~CloudDocs/hedoniq back/hedoniq-backend"
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# (optionnel) modifie .env si besoin (SECRET_KEY, DATABASE_URL)
python -c "from app.database import engine, Base; Base.metadata.create_all(bind=engine); print('Tables OK')"
uvicorn app.main:app --reload
```

Swagger: http://127.0.0.1:8000/docs

## Endpoints
- POST /signup  → crée un utilisateur et renvoie un JWT
- POST /login   → authentifie et renvoie un JWT
- GET  /me      → requiert Bearer token
- POST /posts   → créer un post (auth)
- GET  /posts   → lister mes posts (auth)
- DELETE /posts/{id} → supprimer mon post (auth)

## Notes
- Variables d’environnement dans `.env`
- Base MySQL ou SQLite selon `DATABASE_URL`
- Sécurité CORS à restreindre en production
