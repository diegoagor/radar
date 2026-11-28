"""Command line entry point.

uv run radar ingest          # fetch news and store them
uv run radar stats           # quick look at what is in the database
"""

from __future__ import annotations

import argparse
import sys

from radar.config import DEFAULT_WATCHLIST, load_watchlist
from radar.ingest import fetch_all
from radar.storage import DEFAULT_DB, connect, save_articles


def cmd_ingest(args: argparse.Namespace) -> int:
    entities = load_watchlist(args.watchlist)
    articles, errors = fetch_all(entities)
    with connect(args.db) as con:
        new = save_articles(con, articles)
    print(f"Fetched {len(articles)} articles from {len(entities)} entities, {new} new.")
    for err in errors:
        print(f"  ERROR {err}", file=sys.stderr)
    # Exit code != 0 only if every feed failed: partial failures are logged, not fatal.
    return 1 if errors and len(errors) == len(entities) else 0


def cmd_stats(args: argparse.Namespace) -> int:
    with connect(args.db) as con:
        rows = con.execute(
            """
            SELECT entity, count(*) AS n, max(published_at) AS last_published
            FROM articles GROUP BY entity ORDER BY n DESC
            """
        ).fetchall()
    if not rows:
        print("Database is empty. Run: uv run radar ingest")
        return 0
    print(f"{'entity':<20}{'articles':>10}  last_published")
    for entity, n, last in rows:
        print(f"{entity:<20}{n:>10}  {last}")
    return 0


def main(argv: list[str] | None = None) -> int:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--db", default=DEFAULT_DB, help="DuckDB file path")
    common.add_argument("--watchlist", default=DEFAULT_WATCHLIST, help="YAML watchlist")

    parser = argparse.ArgumentParser(prog="radar")
    sub = parser.add_subparsers(dest="command", required=True)
    for name, func, help_text in [
        ("ingest", cmd_ingest, "fetch news and store them"),
        ("stats", cmd_stats, "summary of stored articles"),
    ]:
        sub.add_parser(name, parents=[common], help=help_text).set_defaults(func=func)
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
