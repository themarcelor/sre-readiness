# Contributing to SRE Readiness

Welcome! We're glad you're here. This project is designed to be approachable for engineers at any level, and we especially encourage first-time contributors. If you've never opened a PR before, this is a great place to start.

## How the project works

SRE Readiness scores services on production readiness by running **crawlers** (data gatherers) and **checkers** (validators) against a service catalog.

```
Service Catalog
    |
    v
[ Crawlers ] ---> gather raw data from external systems (Prometheus, PagerDuty, wikis, etc.)
    |
    v
[ Store ]    ---> holds the raw crawler results in memory
    |
    v
[ Checkers ] ---> validate the data and produce a weighted score (0.0 - 1.0)
    |
    v
[ Scorecard ] --> aggregated readiness grade per service (Perfect / Good / NeedsWork / Zero)
```

The beauty of this architecture is that adding a new readiness signal is just two small files — a crawler and a checker — plus registering them. No need to touch the scoring engine or the rest of the codebase.

## Getting started

### Prerequisites

- Python 3.9+
- `pip install -e .` from the project root
- `pip install -r requirements.txt` (for pytest)

### Running the tests

```bash
pytest -v
```

All tests should pass before you open a PR.

### Running the simulation

The simulation script generates a realistic service catalog and runs the full crawl-and-score pipeline so you can see the framework in action:

```bash
python scripts/simulate.py
```

You should see output like this:

```
Wrote 28 services to sample_data/services.json

Crawling 28 services ...
Scoring ...

Service                               Score  Status
--------------------------------------------------------
fix-engine                           100.0%  Perfect
positions-aggregator                 100.0%  Perfect
reconciliation-engine                100.0%  Perfect
execution-gateway                     98.7%  Good
portfolio-service                     98.4%  Good
market-data-feed                      98.4%  Good
client-reporting-service              98.4%  Good
data-lake-ingestion                   98.4%  Good
reference-data-service                97.6%  Good
risk-engine                           96.8%  Good
pricing-service                       96.2%  Good
regulatory-reporting-batch            96.2%  Good
notification-service                  96.2%  Good
api-gateway                           95.2%  Good
order-management-service              94.3%  Good
compliance-monitor                    94.3%  Good
auth-service                          94.3%  Good
fee-calculator                        92.9%  Good
nav-calculator                        88.6%  Good
investor-portal-api                   88.6%  Good
fund-accounting-service               88.6%  Good
cash-management-service               66.7%  NeedsWork
document-generation-worker            65.4%  NeedsWork
audit-log-service                     64.1%  NeedsWork
kyc-verification-service              64.1%  NeedsWork
analytics-query-service               26.7%  NeedsWork
etl-scheduler                          5.7%  NeedsWork
internal-admin-dashboard               5.7%  NeedsWork

Total services: 28
  Good: 18
  NeedsWork: 7
  Perfect: 3
```

Note: scores with a random component (like synthetic monitoring coverage) will vary slightly between runs. That's expected.

## Adding a new crawler + checker

This is the most common and impactful type of contribution. Here's the step-by-step:

### 1. Create the crawler

Add a new file in `src/sre_readiness/crawlers/`. Your crawler must extend the `Crawler` ABC:

```python
# src/sre_readiness/crawlers/my_signal.py
from sre_readiness.crawlers.base import Crawler
from sre_readiness.models.scorecard import CrawlerResult
from sre_readiness.models.service import Service


class MySignalCrawler(Crawler):
    def initialize_clients(self) -> None:
        # Set up API clients, auth tokens, etc.
        pass

    def run_crawler(self, service: Service) -> CrawlerResult:
        # Fetch data from the external system.
        # Store the raw response in data_dump — let the checker
        # decide what to do with it.
        return CrawlerResult(
            service_name=service.name,
            data_source=self.get_name(),
            found=True,  # or False if no data was found
            data_dump={"raw": "..."},
        )

    def get_name(self) -> str:
        return "my_signal"
```

### 2. Create the checker

Add a matching file in `src/sre_readiness/checks/`:

```python
# src/sre_readiness/checks/my_signal.py
from sre_readiness.checks.base import Checker
from sre_readiness.models.scorecard import CheckResult, CrawlerResult


class MySignalChecker(Checker):
    def __init__(self) -> None:
        self._weight = 2.0  # how important is this signal?
        self.set_defaults()

    def set_defaults(self) -> None:
        pass

    def run_check(self, crawler_results: list[CrawlerResult]) -> CheckResult:
        for result in crawler_results:
            if result.data_source == "my_signal":
                # Compute a score between 0.0 and 1.0
                score = 1.0 if result.found else 0.0
                return CheckResult(
                    state=score,
                    message="My signal looks good" if result.found else "Missing",
                    weight=self._weight,
                )
        return CheckResult(state=0.0, message="No data found", weight=self._weight)

    def get_weight(self) -> float:
        return self._weight

    def get_target_data_sources(self) -> list[str]:
        return ["my_signal"]
```

### 3. Register both

Add your crawler to `src/sre_readiness/crawlers/registry.py` and your checker to `src/sre_readiness/checks/registry.py`. Just import the class and add it to the dict.

### 4. Write tests

Add test cases in `tests/test_crawlers.py` and `tests/test_checks.py`. Look at the existing tests for patterns — most are just a few lines each.

### 5. Verify with the API

Start the local API and confirm your new signal shows up:

```bash
python -m sre_readiness serve &
curl -X POST http://localhost:8080/api/v1/crawl
curl -X POST http://localhost:8080/api/v1/score
curl http://localhost:8080/api/v1/scorecards/order-management-service | python -m json.tool
```

Your new check should appear in the scorecard's `check_results`.

### 6. Open a PR

Run `pytest -v` to make sure everything passes, then open a PR. We'll review it quickly.

## Backlog — good first issues

Here are some concrete ideas for contributions, roughly ordered from beginner-friendly to more involved:

### New crawlers & checkers

- **Tempo traces** — Implement a crawler that queries a Tempo API for distributed tracing coverage, and a checker that scores services based on whether they have trace instrumentation (e.g., percentage of endpoints emitting spans).
- **SLO compliance** — Crawler that fetches SLO definitions and burn-rate data from Prometheus/Sloth, checker that scores based on remaining error budget.
- **Dependency mapping** — Crawler that queries a service mesh or API gateway for upstream/downstream dependencies, checker that validates all dependencies are documented in the service catalog.
- **Container image scanning** — Crawler that checks a container registry for vulnerability scan results, checker that scores based on severity counts.
- **CI/CD pipeline health** — Crawler that queries a CI system for deployment frequency and failure rates, checker that validates services meet deployment hygiene thresholds.
- **Capacity planning** — Crawler that pulls resource utilization metrics from Prometheus (CPU, memory, disk), checker that flags services running hot or without autoscaling.

### Platform features

- **Create an MCP server to consult scores and guidelines** — Build a Model Context Protocol server that lets engineers ask an LLM "how do I improve my service's readiness score?" and get actionable, context-aware suggestions based on their current scorecard. The MCP should expose tools for querying scores, listing failing checks, and retrieving remediation guidelines.
- **Reporter: Slack integration** — Wire up `reporter.post_leaderboard()` to actually post to a Slack channel via the `SLACK_WEBHOOK_URL` environment variable. The Reporter CronJob in the Helm chart already passes this env var — just need to implement the HTTP POST.
- **Reporter: HTML scorecards** — Implement `reporter.generate_report()` to output a styled HTML report with per-service breakdowns.
- **Persistent storage backend** — Implement the `Store` ABC with a SQLite or PostgreSQL backend so crawler results survive restarts. The HTTP API currently uses an in-memory store, so results are lost when the pod restarts.
- **Grafana dashboard provisioning** — Create a Grafana dashboard JSON model that queries the `readiness_score` metric with template variable dropdowns for `service_name`, `tier`, `team`, and `check`. Add it to the Helm chart as a ConfigMap so it gets auto-provisioned.
- **CLI: filter by team/tier** — Add `--team` and `--tier` flags to the CLI so you can score a subset of services.

## Guidelines

- **Keep crawlers thin.** They should fetch and store raw data, not interpret it. Leave the interpretation to the checker.
- **Keep checkers focused.** One checker per signal. The `state` field should be a float between 0.0 and 1.0 — think of it as "how ready is this service on this dimension?"
- **Pick a sensible weight.** Most operational checks (alerts, dashboards, on-call) use a weight of 2.0. Metadata/hygiene checks use 1.0-1.5. The weight reflects how much this signal matters for production readiness.
- **Simulate when you can't hit the real API.** All existing crawlers fall back to simulated data when the external system is unreachable. This lets anyone run the full pipeline locally.
- **Write tests.** Even simple ones. They help reviewers understand your intent and protect against regressions.
- **Think about the Grafana dashboard.** Every new checker automatically becomes a label value on the `readiness_score` metric (`check="your_signal"`). Service owners can filter by it in the Grafana dashboard's dropdown — no extra wiring needed.

## Deployment overview

The project ships with a Helm chart (`chart/sre-readiness/`) that deploys three components:

| Component | K8s resource | Schedule | What it does |
|---|---|---|---|
| **NightCrawler** | CronJob | `0 2 * * *` (nightly) | Runs all crawlers + scoring, emits OTel metrics |
| **Reporter** | CronJob | `0 9 * * 1` (Mondays) | Posts a readiness leaderboard to Slack |
| **API** | Deployment + Service | always-on | HTTP API for on-demand queries and triggers |

The `EXECUTION_MODE` environment variable (`crawler`, `reporter`, `api`) tells the container which mode to run. See the README for full details.

## Questions?

Open an issue or drop a message in `#sre-readiness` on Slack. There are no silly questions — we've all been there.
