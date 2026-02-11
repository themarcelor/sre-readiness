# SRE Readiness

Production readiness automation framework that crawls service metadata and scores services on SRE best practices.

## Architecture

```
                    ┌──────────────────────────────────────────────────┐
                    │                  Kubernetes                      │
                    │                                                  │
                    │  ┌─────────────┐    ┌─────────────────────────┐ │
                    │  │ NightCrawler│    │      HTTP API           │ │
                    │  │  CronJob    │    │     (Deployment)        │ │
                    │  │ 02:00 UTC   │    │                         │ │
                    │  │             │    │  GET  /api/v1/scorecards│ │
  ┌──────────┐     │  │ EXECUTION_  │    │  POST /api/v1/crawl     │ │
  │ Service  │────▶│  │ MODE=crawler│    │  POST /api/v1/score     │ │
  │ Catalog  │     │  └──────┬──────┘    └────────────┬────────────┘ │
  │ (JSON)   │     │         │                        │              │
  └──────────┘     │         ▼                        ▼              │
                    │  ┌─────────────────────────────────────┐       │
                    │  │          Score Engine                │       │
                    │  │  Crawlers → Store → Checkers → OTel │       │
                    │  └─────────────────┬───────────────────┘       │
                    │                    │                            │
                    │  ┌─────────────┐   │   ┌──────────────────┐   │
                    │  │  Reporter   │   │   │  OTel Collector   │   │
                    │  │  CronJob    │   │   │                  │   │
                    │  │  Mon 09:00  │◀──┘   │  readiness_score │   │
                    │  │  → Slack    │       │  {service, tier, │   │
                    │  └─────────────┘       │   team, check}   │   │
                    │                        └────────┬─────────┘   │
                    └─────────────────────────────────┼──────────────┘
                                                      ▼
                                              ┌──────────────┐
                                              │   Grafana     │
                                              │  Dashboards   │
                                              └──────────────┘
```

- **Crawlers** gather data from external systems (Prometheus, PagerDuty, wikis, etc.)
- **Checkers** validate crawler results and produce weighted scores
- **ScoreEngine** orchestrates the pipeline and calculates readiness scorecards
- **Telemetry** emits `readiness_score` gauges via OpenTelemetry for Grafana dashboards
- **HTTP API** exposes store data and on-demand crawl/score triggers

Both Crawlers and Checkers use ABC abstract classes, making it easy to add new data sources and validation rules.

## Quick Start

```bash
pip install -e .

# Run crawlers
python -m sre_readiness crawl

# Crawl + score in one shot (NightCrawler mode)
python -m sre_readiness crawl --score

# Score services
python -m sre_readiness score

# Start the HTTP API
python -m sre_readiness serve --port 8080

# Generate reports (stubs)
python -m sre_readiness report
```

### Environment variables

| Variable | Description | Default |
|---|---|---|
| `EXECUTION_MODE` | Set to `crawler`, `reporter`, or `api` to pick a default command | — |
| `CATALOG_PATH` | Path to the service catalog JSON | `sample_data/services.json` |
| `API_PORT` | HTTP API listen port | `8080` |
| `OTEL_METRICS_ENABLED` | Enable OpenTelemetry metrics (`true`/`false`) | `false` |
| `OTEL_EXPORTER_OTLP_ENDPOINT` | OTel collector gRPC endpoint | `http://localhost:4317` |
| `SLACK_WEBHOOK_URL` | Slack incoming webhook for reporter | — |

## HTTP API

```bash
# List services in the catalog
curl http://localhost:8080/api/v1/services

# Trigger a crawl
curl -X POST http://localhost:8080/api/v1/crawl

# Trigger a crawl for a single service
curl -X POST http://localhost:8080/api/v1/crawl/payment-api

# Run scoring (emits OTel metrics)
curl -X POST http://localhost:8080/api/v1/score

# Get all scorecards
curl http://localhost:8080/api/v1/scorecards

# Get scorecard for a single service
curl http://localhost:8080/api/v1/scorecards/payment-api

# Get raw crawler results for a service
curl http://localhost:8080/api/v1/results/payment-api
```

## Docker

```bash
# Start the API
docker compose up api

# Run the NightCrawler one-shot
docker compose run --rm nightcrawler

# Run the reporter one-shot
docker compose run --rm reporter
```

## Kubernetes (Helm)

```bash
helm install sre-readiness chart/sre-readiness \
  --set image.repository=myregistry/sre-readiness \
  --set image.tag=v0.1.0 \
  --set reporter.slack.webhookUrl=https://hooks.slack.com/services/...
```

This deploys:
- **NightCrawler** CronJob — runs crawlers + scoring nightly at 02:00 UTC
- **Reporter** CronJob — posts a Slack leaderboard every Monday at 09:00 UTC
- **API** Deployment + Service — HTTP API for on-demand queries and triggers

## Grafana Dashboard

The `readiness_score` metric emitted via OpenTelemetry is designed for a Grafana dashboard with template variable dropdowns:

- **service_name** — filter to a specific service
- **tier** — filter by tier (1, 2, 3)
- **team** — filter by owning team
- **check** — filter by check type (inventory, dashboard, alerts, oncall, playbook, synthetic_monitoring, _overall)

This lets any service owner drill into their readiness posture and track progress over time.

## Tests

```bash
pip install -r requirements.txt
pytest
```

## Adding a New Check

1. Create a crawler in `src/sre_readiness/crawlers/` implementing the `Crawler` ABC
2. Register it in `crawlers/registry.py`
3. Create a checker in `src/sre_readiness/checks/` implementing the `Checker` ABC
4. Register it in `checks/registry.py`

See [CONTRIBUTING.md](CONTRIBUTING.md) for a detailed walkthrough.
