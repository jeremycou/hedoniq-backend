.PHONY: imports lint test ci precommit-install db-rev db-up db-down db-stamp db-current
PY ?= python

imports:
	git ls-files '*.py' | grep -v '^app/routers/posts.py$' | xargs -n200 pre-commit run --hook-stage manual move-imports-top --files || true

lint:
	pre-commit run --all-files

test:
	$(PY) -m pytest -q

ci: imports lint test

precommit-install:
	pre-commit install

smoke:
	bash scripts/smoke.sh

db-current:
	alembic current


db-rev:
	@read -p "Message de migration (m): " m; alembic revision --autogenerate -m "$$m"


db-up:
	alembic upgrade head


db-down:
	alembic downgrade -1


db-stamp:
	alembic stamp head

# --- DB / Alembic ---
alembic-rev: ## Génère une révision (utiliser: make alembic-rev m="message")
	alembic -c alembic.ini revision -m "$(m)" --autogenerate

alembic-up: ## Upgrade vers head
	alembic -c alembic.ini upgrade head

alembic-down: ## Downgrade d'un cran
	alembic -c alembic.ini downgrade -1

db-reset: ## Reset dev.db et applique head
	rm -f dev.db && alembic -c alembic.ini upgrade head
