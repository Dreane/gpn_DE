"""Утилиты работы с PostgreSQL и хеширование"""

import hashlib
from contextlib import contextmanager

import psycopg2

from config import DB

HASH_DELIMITER = "^^"
NULL_PLACEHOLDER = "-1"

@contextmanager
def get_connection():
    """Контекстный менеджер соединения с БД"""
    conn = psycopg2.connect(DB.dsn)
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _normalize(value) -> str:
    """Приведение бизнес-ключа к каноничному виду перед хешированием"""
    if value is None or str(value).strip() == "":
        return NULL_PLACEHOLDER
    return str(value).strip().upper()


def hash_key(*business_keys) -> str:
    """Хеш-ключ хаба/линка: MD5 от нормализованных бизнес-ключей через разделитель"""
    payload = HASH_DELIMITER.join(_normalize(k) for k in business_keys)
    return hashlib.md5(payload.encode("utf-8")).hexdigest()


def hash_diff(*attributes) -> str:
    """Хеш изменяемых атрибутов сателлита"""
    payload = HASH_DELIMITER.join("" if a is None else str(a) for a in attributes)
    return hashlib.md5(payload.encode("utf-8")).hexdigest()


def run_sql_file(conn, path: str) -> None:
    """Выполение DDL-скрипта из файла"""
    with open(path, "r", encoding="utf-8") as f:
        sql = f.read()
    with conn.cursor() as cur:
        cur.execute(sql)
