from __future__ import annotations

from functools import lru_cache
from urllib.parse import urlparse, parse_qs

import pymysql
from flask import current_app


@lru_cache(maxsize=8)
def _normalize_database_url(database_url: str):
    parsed = urlparse(database_url)
    if parsed.scheme not in {"mysql", "mysql+pymysql"}:
        raise RuntimeError(f"Unsupported DATABASE_URL scheme '{parsed.scheme}'. Expected mysql+pymysql.")

    query = parse_qs(parsed.query)
    return {
        "host": parsed.hostname or "127.0.0.1",
        "port": parsed.port or 3306,
        "user": parsed.username or "",
        "password": parsed.password or "",
        "database": parsed.path.lstrip("/"),
        "unix_socket": query.get("socket", [""])[0] or "",
        "charset": query.get("charset", ["utf8mb4"])[0],
    }


def build_connection_params() -> dict:
    config = current_app.config
    database_url = (config.get("DATABASE_URL") or "").strip()

    if database_url:
        return _normalize_database_url(database_url)

    driver = config.get("DB_CONNECTION", "mysql")
    if driver != "mysql":
        raise RuntimeError(f"Unsupported DB_CONNECTION '{driver}'. This starter currently expects MySQL.")

    params = {
        "host": config.get("DB_HOST", "127.0.0.1"),
        "port": int(config.get("DB_PORT", 3306)),
        "user": config.get("DB_USERNAME"),
        "password": config.get("DB_PASSWORD"),
        "database": config.get("DB_DATABASE"),
        "charset": "utf8mb4",
    }

    socket_path = (config.get("DB_SOCKET") or "").strip()
    if socket_path:
        params["unix_socket"] = socket_path

    return params


def get_connection():
    return pymysql.connect(
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
        **build_connection_params(),
    )


def fetch_all(sql: str, params: dict | None = None) -> list[dict]:
    connection = get_connection()
    try:
        with connection.cursor() as cursor:
            cursor.execute(sql, params or {})
            return list(cursor.fetchall())
    finally:
        connection.close()
