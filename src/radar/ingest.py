"""Fetch news from Google News RSS and normalise them into flat records."""

from __future__ import annotations

import hashlib
import re
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from time import struct_time
from urllib.parse import quote_plus

import feedparser
import httpx

from radar.config import Entity

GOOGLE_NEWS_RSS = "https://news.google.com/rss/search?q={q}&hl={hl}&gl={gl}&ceid={gl}:{lang}"
USER_AGENT = "radar/0.1 (personal news monitor)"


@dataclass(frozen=True)
class Article:
    article_id: str  # stable hash, used for deduplication
    entity: str
    category: str
    title: str
    source: str | None
    url: str
    published_at: datetime | None
    fetched_at: datetime

    def to_row(self) -> dict:
        return asdict(self)


def build_url(entity: Entity) -> str:
    hl = f"{entity.lang}-{entity.country}"
    return GOOGLE_NEWS_RSS.format(
        q=quote_plus(entity.query), hl=hl, gl=entity.country, lang=entity.lang
    )


def normalise_title(title: str) -> str:
    """Lowercase, drop the trailing ' - Source' Google adds, collapse spaces.

    The same story syndicated by two outlets usually keeps the same headline,
    so the normalised title is a better dedup key than the URL.
    """
    title = re.sub(r"\s+-\s+[^-]+$", "", title)
    return re.sub(r"\s+", " ", title).strip().lower()


def make_id(entity: str, title: str) -> str:
    key = f"{entity}|{normalise_title(title)}"
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:16]


def _to_datetime(value: struct_time | None) -> datetime | None:
    if value is None:
        return None
    return datetime(*value[:6], tzinfo=UTC)


def parse_feed(content: bytes | str, entity: Entity, fetched_at: datetime) -> list[Article]:
    """Turn raw RSS content into Article records (pure function, easy to test)."""
    feed = feedparser.parse(content)
    articles: dict[str, Article] = {}
    for item in feed.entries:
        title = item.get("title", "").strip()
        link = item.get("link", "").strip()
        if not title or not link:
            continue
        source = item.get("source", {}).get("title") if item.get("source") else None
        article = Article(
            article_id=make_id(entity.name, title),
            entity=entity.name,
            category=entity.category,
            title=title,
            source=source,
            url=link,
            published_at=_to_datetime(item.get("published_parsed")),
            fetched_at=fetched_at,
        )
        articles.setdefault(article.article_id, article)  # dedup inside the same feed
    return list(articles.values())


def fetch_entity(entity: Entity, client: httpx.Client) -> list[Article]:
    response = client.get(build_url(entity))
    response.raise_for_status()
    return parse_feed(response.content, entity, fetched_at=datetime.now(UTC))


def fetch_all(entities: list[Entity], timeout: float = 20.0) -> tuple[list[Article], list[str]]:
    """Fetch every entity. One failing feed must not stop the others.

    Returns (articles, errors) so the caller can log or alert on failures.
    """
    articles: list[Article] = []
    errors: list[str] = []
    headers = {"User-Agent": USER_AGENT}
    with httpx.Client(timeout=timeout, headers=headers, follow_redirects=True) as client:
        for entity in entities:
            try:
                articles.extend(fetch_entity(entity, client))
            except httpx.HTTPError as exc:
                errors.append(f"{entity.name}: {exc}")
    return articles, errors
