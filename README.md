# Radar

Personal news monitor: it reads news about a watchlist of entities (companies, football clubs, the transfer market), classifies the events, keeps a dynamic risk score per entity and sends an alert when something important happens.

It's a hobby project, built to practise the full data-science lifecycle end to end: ingestion, labelling, classical models vs LLMs, evaluation, anomaly detection, scoring, deployment, monitoring and feedback.

## Architecture (target)

```
Google News RSS / GDELT
        │
        ▼
 ingest ──► DuckDB (articles)
        │
        ▼
 classify: baseline (TF-IDF + LogReg)  vs  LLM (structured JSON)   ← evaluated on a labelled golden set, tracked in MLflow
        │
        ▼
 triggers (rules on extracted fields) + anomaly detection (volume of negative news)
        │
        ▼
 dynamic risk score per entity (severity × exponential time decay)
        │
        ▼
 Telegram alert + daily LLM summary   ──►  👍/👎 feedback becomes new labels
```

## Status

- [x] **Weekend 1** – ingestion, storage, tests, CI
- [ ] Weekend 2 – golden set + baseline classifier + MLflow
- [ ] Weekend 3 – LLM classifier with structured output + champion/challenger evaluation
- [ ] Weekend 4 – triggers, anomaly detection, risk score, Telegram alerts
- [ ] Weekend 5 – Docker, scheduled runs in GitHub Actions, feedback loop and monitoring
- [ ] Weekend 6 – agentic daily summary, model card, write-up

Details in [docs/ROADMAP.md](docs/ROADMAP.md).

## Quick start

Requires [uv](https://docs.astral.sh/uv/) and Python ≥ 3.11.

```bash
uv sync                    # create .venv and install dependencies
uv run radar ingest        # fetch news for the entities in config/watchlist.yaml
uv run radar stats         # what's in the database
uv run pytest              # tests
uv run ruff check .        # lint
```

Edit `config/watchlist.yaml` to change what is monitored.

## Project layout

```
config/watchlist.yaml     entities to monitor
src/radar/config.py       watchlist loading and validation
src/radar/ingest.py       Google News RSS fetch + normalisation + dedup
src/radar/storage.py      DuckDB schema and idempotent inserts
src/radar/cli.py          command line entry point
tests/                    unit tests (offline, using a fixture feed)
.github/workflows/ci.yml  lint + tests on every push
```
