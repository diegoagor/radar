"""DuckDB storage. One file, plain SQL, no server."""

from __future__ import annotations

from pathlib import Path

import duckdb

from radar.ingest import Article

DEFAULT_DB = Path("data/radar.duckdb")

SCHEMA = """
CREATE TABLE IF NOT EXISTS articles (
    article_id   VARCHAR PRIMARY KEY,
    entity       VARCHAR NOT NULL,
    category     VARCHAR NOT NULL,
    title        VARCHAR NOT NULL,
    source       VARCHAR,
    url          VARCHAR NOT NULL,
    published_at TIMESTAMPTZ,
    fetched_at   TIMESTAMPTZ NOT NULL
);
"""


def connect(path: Path | str = DEFAULT_DB) -> duckdb.DuckDBPyConnection:
    if str(path) != ":memory:":
        Path(path).parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(path))
    con.execute(SCHEMA)
    return con


def save_articles(con: duckdb.DuckDBPyConnection, articles: list[Article]) -> int:
    """Insert new articles, ignore the ones already stored. Returns how many were new."""
    if not articles:
        return 0
    before = con.execute("SELECT count(*) FROM articles").fetchone()[0]
    rows = [
        (
            a.article_id,
            a.entity,
            a.category,
            a.title,
            a.source,
            a.url,
            a.published_at,
            a.fetched_at,
        )
        for a in articles
    ]
    con.executemany(
        "INSERT OR IGNORE INTO articles VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        rows,
    )
    after = con.execute("SELECT count(*) FROM articles").fetchone()[0]
    return after - before
