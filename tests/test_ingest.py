from datetime import UTC, datetime
from pathlib import Path

import pytest

from radar.config import Entity, load_watchlist
from radar.ingest import build_url, make_id, normalise_title, parse_feed
from radar.storage import connect, save_articles

FIXTURE = Path(__file__).parent / "fixtures" / "google_news_sample.xml"
ENTITY = Entity(name="telefonica", category="company", query='"Telefónica" ciberataque')
NOW = datetime(2026, 11, 28, 12, 0, tzinfo=UTC)


def test_normalise_title_drops_source_suffix():
    assert normalise_title("Hackeo en Telefónica  - El País") == "hackeo en telefónica"


def test_same_headline_from_two_outlets_has_same_id():
    a = make_id("telefonica", "Ciberataque a Telefónica - El País")
    b = make_id("telefonica", "Ciberataque a Telefónica - Expansión")
    assert a == b


def test_build_url_encodes_query():
    url = build_url(ENTITY)
    assert url.startswith("https://news.google.com/rss/search?q=")
    assert "%22Telef" in url  # quotes and accents are encoded
    assert "hl=es-ES" in url and "gl=ES" in url


def test_parse_feed_dedups_and_skips_empty_items():
    articles = parse_feed(FIXTURE.read_bytes(), ENTITY, fetched_at=NOW)
    # 4 items: 2 are the same story, 1 has no title -> 2 unique articles
    assert len(articles) == 2
    first = articles[0]
    assert first.entity == "telefonica"
    assert first.source == "El País"
    assert first.published_at == datetime(2026, 11, 27, 9, 15, tzinfo=UTC)


def test_save_articles_is_idempotent():
    articles = parse_feed(FIXTURE.read_bytes(), ENTITY, fetched_at=NOW)
    con = connect(":memory:")
    assert save_articles(con, articles) == 2
    assert save_articles(con, articles) == 0  # running twice adds nothing
    assert con.execute("SELECT count(*) FROM articles").fetchone()[0] == 2


def test_watchlist_rejects_duplicates(tmp_path):
    cfg = tmp_path / "w.yaml"
    cfg.write_text(
        "entities:\n"
        "  - {name: a, category: company, query: x}\n"
        "  - {name: a, category: company, query: y}\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="Duplicated"):
        load_watchlist(cfg)


def test_repo_watchlist_loads():
    entities = load_watchlist(Path(__file__).parents[1] / "config" / "watchlist.yaml")
    assert len(entities) >= 1
