"""Инициализация БД: накат DDL-скриптов для слоёв STG и DDS"""

import os
import sys

from db import get_connection, run_sql_file

DDL_DIR = os.path.join(os.path.dirname(__file__), "..", "ddl")
DDL_FILES = ["01_stg.sql", "02_dds.sql"]


def main() -> int:
    with get_connection() as conn:
        for fname in DDL_FILES:
            path = os.path.normpath(os.path.join(DDL_DIR, fname))
            run_sql_file(conn, path)
            print(f"[init] выполнен {fname}")
    print("[init] схемы STG и DDS готовы")
    return 0


if __name__ == "__main__":
    sys.exit(main())
