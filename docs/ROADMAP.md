# Roadmap

Each weekend ends with something that runs and a commit/PR. Use one branch per weekend (`git switch -c w2-baseline`), open a PR and let CI pass before merging: that is the habit to practise.

## Weekend 1 – Ingestion, storage, CI ✅
- Google News RSS per entity, normalisation, dedup by normalised headline.
- DuckDB with idempotent inserts.
- Tests offline with a fixture feed; CI with ruff + pytest.
- **Practise:** run `uv run radar ingest` a few times over several days so you accumulate data.

## Weekend 2 – Golden set + baseline classifier
- Define the label taxonomy (e.g. `cyber_attack`, `data_breach`, `regulatory_fine`, `transfer`, `injury`, `other`).
- Label ~300 articles (CSV or notebook). Write labelling guidelines in `docs/labelling.md`.
- Baseline: TF-IDF + logistic regression. Stratified split, precision/recall per class, confusion matrix.
- Track runs in MLflow (`uv add --dev mlflow`, `uv run mlflow ui`).

## Weekend 3 – LLM classifier
- LLM with structured output (pydantic schema: `event_type`, `entity`, `amount`, `confidence`, `evidence`).
- Version the prompt; log every prompt version as an MLflow run on the same golden set.
- Champion/challenger: compare against the baseline on precision, recall, cost and latency. Write down the failure cases.

## Weekend 4 – Triggers, anomalies, score, alerts
- Trigger rules on extracted fields (e.g. `cyber_attack` with confidence > 0.8; `transfer` with fee ≥ 200M).
- Anomaly detection on daily negative-news volume per entity (rolling z-score or Poisson).
- Risk score per entity: sum of severity × exp(-λ·age); report an interval, not just a point.
- Telegram bot (@BotFather) for alerts.

## Weekend 5 – Deployment and monitoring
- Dockerfile.
- Scheduled workflow in GitHub Actions (`schedule: cron`), secrets in repo settings.
- Persistent storage outside the runner (MotherDuck or Postgres free tier).
- Feedback: 👍/👎 buttons read with Telegram `getUpdates` on each run → new labels → alert precision over time.

## Weekend 6 – Agent, documentation
- Daily summary agent with tools (`search_news`, `get_entity_history`, `send_alert`), citing links.
- Model card: data, metrics, limitations, known biases, how it is monitored.
- Architecture diagram in the README.
