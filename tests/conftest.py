import os

# Forcer une base SQLite pendant les tests, quoi qu'il arrive
os.environ.setdefault("DATABASE_URL", "sqlite:///./hedoniq_test.db")
