"""Конфигурация подключения к PostgreSQL и параметров источника"""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class DBConfig:
    host: str = os.getenv("PG_HOST", "localhost")
    port: int = int(os.getenv("PG_PORT", "5432"))
    dbname: str = os.getenv("PG_DATABASE", "dwh")
    user: str = os.getenv("PG_USER", "postgres")
    password: str = os.getenv("PG_PASSWORD", "postgres")

    @property
    def dsn(self) -> str:
        return (
            f"host={self.host} port={self.port} dbname={self.dbname} "
            f"user={self.user} password={self.password}"
        )

SOURCE_URL = os.getenv("SOURCE_URL", "https://jsonplaceholder.typicode.com/posts")
RECORD_SOURCE = os.getenv("RECORD_SOURCE", "jsonplaceholder.posts")

DB = DBConfig()
