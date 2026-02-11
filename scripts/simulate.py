#!/usr/bin/env python3
"""Generates a realistic service catalog and runs the full readiness pipeline.

The catalog resembles the microservice architecture of a private investment
firm: portfolio management, trading, risk, compliance, client reporting,
market data, and supporting infrastructure services.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

# Ensure the src package is importable when running the script directly
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

CATALOG: dict = {
    "services": [
        # ── Trading & Execution ──────────────────────────────────────────
        {
            "name": "order-management-service",
            "team": "trading-systems",
            "tier": 1,
            "repo": "https://github.com/internal/order-management-service",
            "slack_channel": "#trading-systems-oncall",
            "slack_group": "@trading-systems-t1",
            "wiki": "https://wiki.internal/order-management-service",
            "workload_type": "service",
        },
        {
            "name": "execution-gateway",
            "team": "trading-systems",
            "tier": 1,
            "repo": "https://github.com/internal/execution-gateway",
            "slack_channel": "#trading-systems-oncall",
            "slack_group": "@trading-systems-t1",
            "wiki": "https://wiki.internal/execution-gateway",
            "workload_type": "service",
        },
        {
            "name": "fix-engine",
            "team": "trading-systems",
            "tier": 1,
            "repo": "https://github.com/internal/fix-engine",
            "slack_channel": "#trading-systems-oncall",
            "slack_group": "@trading-systems-t1",
            "wiki": "https://wiki.internal/fix-engine",
            "workload_type": "service",
        },
        # ── Portfolio & Positions ────────────────────────────────────────
        {
            "name": "portfolio-service",
            "team": "portfolio-eng",
            "tier": 1,
            "repo": "https://github.com/internal/portfolio-service",
            "slack_channel": "#portfolio-eng-oncall",
            "slack_group": "@portfolio-eng-t1",
            "wiki": "https://wiki.internal/portfolio-service",
            "workload_type": "service",
        },
        {
            "name": "positions-aggregator",
            "team": "portfolio-eng",
            "tier": 1,
            "repo": "https://github.com/internal/positions-aggregator",
            "slack_channel": "#portfolio-eng-oncall",
            "slack_group": "@portfolio-eng-t1",
            "wiki": "https://wiki.internal/positions-aggregator",
            "workload_type": "service",
        },
        {
            "name": "nav-calculator",
            "team": "portfolio-eng",
            "tier": 1,
            "repo": "https://github.com/internal/nav-calculator",
            "slack_channel": "#portfolio-eng-oncall",
            "slack_group": "@portfolio-eng-t1",
            "wiki": "https://wiki.internal/nav-calculator",
            "workload_type": "batch",
        },
        # ── Market Data ──────────────────────────────────────────────────
        {
            "name": "market-data-feed",
            "team": "market-data",
            "tier": 1,
            "repo": "https://github.com/internal/market-data-feed",
            "slack_channel": "#market-data-oncall",
            "slack_group": "@market-data-t1",
            "wiki": "https://wiki.internal/market-data-feed",
            "workload_type": "service",
        },
        {
            "name": "pricing-service",
            "team": "market-data",
            "tier": 1,
            "repo": "https://github.com/internal/pricing-service",
            "slack_channel": "#market-data-oncall",
            "slack_group": "@market-data-t1",
            "wiki": "https://wiki.internal/pricing-service",
            "workload_type": "service",
        },
        {
            "name": "reference-data-service",
            "team": "market-data",
            "tier": 2,
            "repo": "https://github.com/internal/reference-data-service",
            "slack_channel": "#market-data-oncall",
            "slack_group": "@market-data-t2",
            "wiki": "https://wiki.internal/reference-data-service",
            "workload_type": "service",
        },
        # ── Risk & Compliance ────────────────────────────────────────────
        {
            "name": "risk-engine",
            "team": "risk-engineering",
            "tier": 1,
            "repo": "https://github.com/internal/risk-engine",
            "slack_channel": "#risk-eng-oncall",
            "slack_group": "@risk-eng-t1",
            "wiki": "https://wiki.internal/risk-engine",
            "workload_type": "service",
        },
        {
            "name": "compliance-monitor",
            "team": "risk-engineering",
            "tier": 1,
            "repo": "https://github.com/internal/compliance-monitor",
            "slack_channel": "#risk-eng-oncall",
            "slack_group": "@risk-eng-t1",
            "wiki": "https://wiki.internal/compliance-monitor",
            "workload_type": "service",
        },
        {
            "name": "regulatory-reporting-batch",
            "team": "risk-engineering",
            "tier": 2,
            "repo": "https://github.com/internal/regulatory-reporting-batch",
            "slack_channel": "#risk-eng-oncall",
            "slack_group": "@risk-eng-t2",
            "wiki": "https://wiki.internal/regulatory-reporting-batch",
            "workload_type": "batch",
        },
        # ── Client & Investor Services ───────────────────────────────────
        {
            "name": "investor-portal-api",
            "team": "client-services",
            "tier": 1,
            "repo": "https://github.com/internal/investor-portal-api",
            "slack_channel": "#client-services-oncall",
            "slack_group": "@client-services-t1",
            "wiki": "https://wiki.internal/investor-portal-api",
            "workload_type": "service",
        },
        {
            "name": "client-reporting-service",
            "team": "client-services",
            "tier": 2,
            "repo": "https://github.com/internal/client-reporting-service",
            "slack_channel": "#client-services-oncall",
            "slack_group": "@client-services-t2",
            "wiki": "https://wiki.internal/client-reporting-service",
            "workload_type": "service",
        },
        {
            "name": "document-generation-worker",
            "team": "client-services",
            "tier": 2,
            "repo": "https://github.com/internal/document-generation-worker",
            "slack_channel": "#client-services-oncall",
            "slack_group": "@client-services-t2",
            "wiki": "",
            "workload_type": "batch",
        },
        # ── Fund Accounting & Reconciliation ─────────────────────────────
        {
            "name": "fund-accounting-service",
            "team": "fund-ops",
            "tier": 1,
            "repo": "https://github.com/internal/fund-accounting-service",
            "slack_channel": "#fund-ops-oncall",
            "slack_group": "@fund-ops-t1",
            "wiki": "https://wiki.internal/fund-accounting-service",
            "workload_type": "service",
        },
        {
            "name": "reconciliation-engine",
            "team": "fund-ops",
            "tier": 2,
            "repo": "https://github.com/internal/reconciliation-engine",
            "slack_channel": "#fund-ops-oncall",
            "slack_group": "@fund-ops-t2",
            "wiki": "https://wiki.internal/reconciliation-engine",
            "workload_type": "batch",
        },
        {
            "name": "cash-management-service",
            "team": "fund-ops",
            "tier": 2,
            "repo": "https://github.com/internal/cash-management-service",
            "slack_channel": "#fund-ops-oncall",
            "slack_group": "@fund-ops-t2",
            "wiki": "",
            "workload_type": "service",
        },
        # ── Authentication & Platform ────────────────────────────────────
        {
            "name": "auth-service",
            "team": "platform-eng",
            "tier": 1,
            "repo": "https://github.com/internal/auth-service",
            "slack_channel": "#platform-eng-oncall",
            "slack_group": "@platform-eng-t1",
            "wiki": "https://wiki.internal/auth-service",
            "workload_type": "service",
        },
        {
            "name": "api-gateway",
            "team": "platform-eng",
            "tier": 1,
            "repo": "https://github.com/internal/api-gateway",
            "slack_channel": "#platform-eng-oncall",
            "slack_group": "@platform-eng-t1",
            "wiki": "https://wiki.internal/api-gateway",
            "workload_type": "service",
        },
        {
            "name": "notification-service",
            "team": "platform-eng",
            "tier": 2,
            "repo": "https://github.com/internal/notification-service",
            "slack_channel": "#platform-eng-oncall",
            "slack_group": "@platform-eng-t2",
            "wiki": "https://wiki.internal/notification-service",
            "workload_type": "service",
        },
        {
            "name": "audit-log-service",
            "team": "platform-eng",
            "tier": 2,
            "repo": "https://github.com/internal/audit-log-service",
            "slack_channel": "#platform-eng-oncall",
            "slack_group": "@platform-eng-t2",
            "wiki": "",
            "workload_type": "service",
        },
        # ── Data Pipeline & Analytics ────────────────────────────────────
        {
            "name": "data-lake-ingestion",
            "team": "data-engineering",
            "tier": 2,
            "repo": "https://github.com/internal/data-lake-ingestion",
            "slack_channel": "#data-eng-oncall",
            "slack_group": "@data-eng-t2",
            "wiki": "https://wiki.internal/data-lake-ingestion",
            "workload_type": "batch",
        },
        {
            "name": "analytics-query-service",
            "team": "data-engineering",
            "tier": 3,
            "repo": "https://github.com/internal/analytics-query-service",
            "slack_channel": "#data-eng-oncall",
            "slack_group": "",
            "wiki": "",
            "workload_type": "service",
        },
        {
            "name": "etl-scheduler",
            "team": "data-engineering",
            "tier": 3,
            "repo": "https://github.com/internal/etl-scheduler",
            "slack_channel": "",
            "slack_group": "",
            "wiki": "",
            "workload_type": "batch",
        },
        # ── Internal Tools (lower tier, less mature) ─────────────────────
        {
            "name": "internal-admin-dashboard",
            "team": "internal-tools",
            "tier": 3,
            "repo": "https://github.com/internal/internal-admin-dashboard",
            "slack_channel": "",
            "slack_group": "",
            "wiki": "",
            "workload_type": "service",
        },
        {
            "name": "fee-calculator",
            "team": "fund-ops",
            "tier": 2,
            "repo": "https://github.com/internal/fee-calculator",
            "slack_channel": "#fund-ops-oncall",
            "slack_group": "@fund-ops-t2",
            "wiki": "https://wiki.internal/fee-calculator",
            "workload_type": "batch",
        },
        {
            "name": "kyc-verification-service",
            "team": "client-services",
            "tier": 2,
            "repo": "https://github.com/internal/kyc-verification-service",
            "slack_channel": "#client-services-oncall",
            "slack_group": "@client-services-t2",
            "wiki": "",
            "workload_type": "service",
        },
    ]
}


def write_catalog(output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(CATALOG, f, indent=2)
    print(f"Wrote {len(CATALOG['services'])} services to {output_path}")


def run_pipeline(catalog_path: Path) -> None:
    from sre_readiness.catalog.service_catalog import ServiceCatalog
    from sre_readiness.checks.registry import CHECKERS
    from sre_readiness.crawlers.registry import CRAWLERS
    from sre_readiness.scoring.engine import ScoreEngine
    from sre_readiness.storage.store import InMemoryStore

    catalog = ServiceCatalog(catalog_path)
    services = catalog.load()

    store = InMemoryStore()
    for crawler in CRAWLERS.values():
        crawler.initialize_clients()
    engine = ScoreEngine(crawlers=CRAWLERS, checkers=CHECKERS, store=store)

    print(f"\nCrawling {len(services)} services ...")
    engine.crawl(services)

    print("Scoring ...\n")
    scorecards = engine.score(services)

    # Print results
    scorecards.sort(key=lambda s: s.percent_score, reverse=True)
    print(f"{'Service':<35} {'Score':>7}  {'Status':<10}")
    print("-" * 56)
    for sc in scorecards:
        print(f"{sc.service_name:<35} {sc.percent_score:>6.1f}%  {sc.status.value:<10}")

    print(f"\nTotal services: {len(scorecards)}")
    from collections import Counter
    status_counts = Counter(sc.status.value for sc in scorecards)
    for status, count in sorted(status_counts.items()):
        print(f"  {status}: {count}")


if __name__ == "__main__":
    catalog_path = Path(__file__).resolve().parent.parent / "sample_data" / "services.json"
    write_catalog(catalog_path)
    run_pipeline(catalog_path)
