"""One-off: create the app database and user, then the tables (retrieval and saved conversations).

Reads PGADMIN_URL from .env (superuser). Writes DATABASE_URL back to .env.
Never prints passwords.
"""
import secrets
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import os
import psycopg
from psycopg import sql

from rag.config import load_env
from rag.conversations import ConversationStore
from rag.store import PostgresStore

load_env()
admin_url = os.environ.get("PGADMIN_URL")
if not admin_url:
    sys.exit("PGADMIN_URL missing in .env (see .env.example)")

DB, USER = "cclas_rag", "cclas_rag"
env_file = ROOT / ".env"

if "DATABASE_URL" not in os.environ:
    password = secrets.token_urlsafe(24)
    with psycopg.connect(admin_url, autocommit=True) as c:
        if not c.execute("SELECT 1 FROM pg_roles WHERE rolname=%s", (USER,)).fetchone():
            c.execute(sql.SQL("CREATE ROLE {} LOGIN PASSWORD {}").format(
                sql.Identifier(USER), sql.Literal(password)))
        else:
            c.execute(sql.SQL("ALTER ROLE {} PASSWORD {}").format(
                sql.Identifier(USER), sql.Literal(password)))
        if not c.execute("SELECT 1 FROM pg_database WHERE datname=%s", (DB,)).fetchone():
            c.execute(sql.SQL("CREATE DATABASE {} OWNER {}").format(
                sql.Identifier(DB), sql.Identifier(USER)))
    p = urlparse(admin_url)
    url = f"postgresql://{USER}:{password}@{p.hostname}:{p.port or 5432}/{DB}"
    with env_file.open("a", encoding="utf-8") as f:
        f.write(f"\nDATABASE_URL={url}\n")
    os.environ["DATABASE_URL"] = url
    print("created database and role; DATABASE_URL written to .env")

store = PostgresStore()
store.init_schema()
ConversationStore().init_schema()     # users, conversations, messages (the API also creates them)
print("schema ready")
