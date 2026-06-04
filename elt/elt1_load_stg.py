"""ELT 1: загрузка данных из REST-источника в слой STG"""

import sys
from datetime import datetime, timezone

import requests
from psycopg2.extras import execute_values

from config import RECORD_SOURCE, SOURCE_URL
from db import get_connection, hash_diff, hash_key


def extract(url: str) -> list[dict]:
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    if not isinstance(data, list):
        raise ValueError(f"Ожидался список объектов, получено: {type(data)}")
    return data


def transform(rows: list[dict], load_dts: datetime) -> list[tuple]:
    prepared = []
    for r in rows:
        post_id = r.get("id")
        user_id = r.get("userId")
        title = r.get("title")
        body = r.get("body")
        prepared.append(
            (
                user_id,
                post_id,
                title,
                body,
                RECORD_SOURCE,
                load_dts,
                hash_key(post_id),            # hk_post
                hash_key(user_id),            # hk_user
                hash_key(post_id, user_id),   # hk_link
                hash_diff(title, body),       # hash_diff
            )
        )
    return prepared


def load(conn, rows: list[tuple]) -> int:
    with conn.cursor() as cur:
        cur.execute("TRUNCATE TABLE stg.posts;")
        execute_values(
            cur,
            """
            INSERT INTO stg.posts
                (user_id, id, title, body, record_source, load_dts,
                 hk_post, hk_user, hk_link, hash_diff)
            VALUES %s
            """,
            rows,
        )
    return len(rows)


def main() -> int:
    load_dts = datetime.now(timezone.utc)
    print(f"[ELT1] Extract из {SOURCE_URL}")
    raw = extract(SOURCE_URL)
    print(f"[ELT1] Получено записей: {len(raw)}")

    prepared = transform(raw, load_dts)

    with get_connection() as conn:
        loaded = load(conn, prepared)
    print(f"[ELT1] Загружено в stg.posts: {loaded}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
