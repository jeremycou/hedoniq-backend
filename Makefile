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
