"""OpenTelemetry instrumentation for SRE Readiness.

Two categories of metrics:

1. **Crawl maintenance metrics** — operational counters emitted by the
   NightCrawler to track crawl health:
     - ``crawl_runs_total``   (counter, labels: crawler, status)
     - ``crawl_duration_seconds`` (histogram, labels: crawler)

2. **Readiness score metrics** — emitted by the hourly scoring loop in
   the API process:
     - ``readiness_score``    (gauge, labels: service_name, tier, team, check)

The emitted ``readiness_score`` gauge is designed to be scraped by Prometheus
(via the OTel collector's prometheus exporter) and visualised in Grafana with
template variable dropdowns for service_name, tier, team, and check.

When the OTel SDK is not installed the module degrades gracefully.
"""
from __future__ import annotations

import os
import time
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from sre_readiness.models.scorecard import ReadinessScorecard
    from sre_readiness.models.service import Service

_score_gauge = None
_crawl_counter = None
_crawl_histogram = None
_initialised = False


def _init_meter() -> None:
    global _score_gauge, _crawl_counter, _crawl_histogram, _initialised
    if _initialised:
        return
    _initialised = True

    if os.environ.get("OTEL_METRICS_ENABLED", "").lower() not in ("1", "true"):
        return

    try:
        from opentelemetry import metrics
        from opentelemetry.sdk.metrics import MeterProvider
        from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader

        try:
            from opentelemetry.exporter.otlp.proto.grpc.metric_exporter import (
                OTLPMetricExporter,
            )
            exporter = OTLPMetricExporter()
        except ImportError:
            from opentelemetry.sdk.metrics.export import ConsoleMetricExporter
            exporter = ConsoleMetricExporter()

        reader = PeriodicExportingMetricReader(exporter, export_interval_millis=10_000)
        provider = MeterProvider(metric_readers=[reader])
        metrics.set_meter_provider(provider)

        meter = metrics.get_meter("sre_readiness", "0.1.0")

        _score_gauge = meter.create_gauge(
            name="readiness_score",
            description="Per-check readiness score for a service (0.0-1.0)",
            unit="1",
        )
        _crawl_counter = meter.create_counter(
            name="crawl_runs_total",
            description="Total crawler executions",
            unit="1",
        )
        _crawl_histogram = meter.create_histogram(
            name="crawl_duration_seconds",
            description="Time spent executing a single crawler for a service",
            unit="s",
        )
    except ImportError:
        pass


# ── Crawl maintenance metrics ───────────────────────────────────────────────


def record_crawl_success(crawler_name: str, service_name: str, duration: float) -> None:
    """Record a successful crawl run."""
    _init_meter()
    if _crawl_counter is not None:
        _crawl_counter.add(1, attributes={"crawler": crawler_name, "status": "success"})
    if _crawl_histogram is not None:
        _crawl_histogram.record(duration, attributes={"crawler": crawler_name})


def record_crawl_failure(crawler_name: str, service_name: str, duration: float) -> None:
    """Record a failed crawl run."""
    _init_meter()
    if _crawl_counter is not None:
        _crawl_counter.add(1, attributes={"crawler": crawler_name, "status": "failure"})
    if _crawl_histogram is not None:
        _crawl_histogram.record(duration, attributes={"crawler": crawler_name})


# ── Readiness score metrics ─────────────────────────────────────────────────


def emit_scorecards(
    scorecards: list[ReadinessScorecard],
    services: list[Service],
) -> None:
    """Record readiness_score gauge observations for every check result."""
    _init_meter()
    if _score_gauge is None:
        return

    service_map = {s.name: s for s in services}

    for sc in scorecards:
        svc = service_map.get(sc.service_name)
        if svc is None:
            continue

        for check_name, result in sc.check_results.items():
            _score_gauge.set(
                result.state,
                attributes={
                    "service_name": sc.service_name,
                    "tier": str(svc.tier),
                    "team": svc.team,
                    "check": check_name,
                },
            )

        _score_gauge.set(
            sc.percent_score / 100.0,
            attributes={
                "service_name": sc.service_name,
                "tier": str(svc.tier),
                "team": svc.team,
                "check": "_overall",
            },
        )
