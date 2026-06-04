""" ELT 2: загрузка из слоя STG в слой DDS """

import sys

from db import get_connection

# --- Хабы -------------------------------------------------------------

SQL_HUB_POST = """
INSERT INTO dds.hub_post (post_hk, post_bk, load_dts, record_source)
SELECT DISTINCT s.hk_post, s.id, s.load_dts, s.record_source
FROM stg.posts s
WHERE s.id IS NOT NULL
  AND NOT EXISTS (
        SELECT 1 FROM dds.hub_post h WHERE h.post_hk = s.hk_post
  );
"""

SQL_HUB_USER = """
INSERT INTO dds.hub_user (user_hk, user_bk, load_dts, record_source)
SELECT DISTINCT s.hk_user, s.user_id, s.load_dts, s.record_source
FROM stg.posts s
WHERE s.user_id IS NOT NULL
  AND NOT EXISTS (
        SELECT 1 FROM dds.hub_user h WHERE h.user_hk = s.hk_user
  );
"""

# --- Линк -------------------------------------------------------------

SQL_LINK = """
INSERT INTO dds.link_post_user (link_hk, post_hk, user_hk, load_dts, record_source)
SELECT DISTINCT s.hk_link, s.hk_post, s.hk_user, s.load_dts, s.record_source
FROM stg.posts s
WHERE s.id IS NOT NULL AND s.user_id IS NOT NULL
  AND NOT EXISTS (
        SELECT 1 FROM dds.link_post_user l WHERE l.link_hk = s.hk_link
  );
"""

# --- Сателлит ---------------------------------------------------------

SQL_SAT = """
INSERT INTO dds.sat_post_details (post_hk, load_dts, hash_diff, title, body, record_source)
SELECT s.hk_post, s.load_dts, s.hash_diff, s.title, s.body, s.record_source
FROM (
    SELECT DISTINCT ON (hk_post)
           hk_post, load_dts, hash_diff, title, body, record_source
    FROM stg.posts
    WHERE id IS NOT NULL
    ORDER BY hk_post, load_dts DESC
) s
WHERE NOT EXISTS (
    SELECT 1
    FROM dds.sat_post_details cur
    WHERE cur.post_hk = s.hk_post
      AND cur.load_dts = (
            SELECT MAX(load_dts) FROM dds.sat_post_details x WHERE x.post_hk = s.hk_post
      )
      AND cur.hash_diff = s.hash_diff
);
"""

STEPS = [
    ("hub_post", SQL_HUB_POST),
    ("hub_user", SQL_HUB_USER),
    ("link_post_user", SQL_LINK),
    ("sat_post_details", SQL_SAT),
]


def main() -> int:
    with get_connection() as conn:
        with conn.cursor() as cur:
            for name, sql in STEPS:
                cur.execute(sql)
                print(f"[ELT2] {name}: вставлено строк = {cur.rowcount}")
    print("[ELT2] Загрузка в DDS завершена")
    return 0


if __name__ == "__main__":
    sys.exit(main())
