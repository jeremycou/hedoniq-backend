.PHONY: imports lint test ci precommit-install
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
