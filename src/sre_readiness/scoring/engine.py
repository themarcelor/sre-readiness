from __future__ import annotations

import time

from sre_readiness.checks.base import Checker
from sre_readiness.crawlers.base import Crawler
from sre_readiness.models.scorecard import ReadinessScorecard
from sre_readiness.models.service import Service
from sre_readiness.storage.store import Store
from sre_readiness.telemetry import record_crawl_failure, record_crawl_success


class ScoreEngine:
    """Orchestrates crawlers and checkers, calculates readiness scores."""

    def __init__(
        self,
        crawlers: dict[str, Crawler],
        checkers: dict[str, Checker],
        store: Store,
    ) -> None:
        self._crawlers = crawlers
        self._checkers = checkers
        self._store = store

    def crawl(self, services: list[Service]) -> None:
        """Run all crawlers and emit crawl maintenance metrics."""
        for service in services:
            for crawler in self._crawlers.values():
                t0 = time.monotonic()
                try:
                    result = crawler.run_crawler(service)
                    self._store.save(result)
                    duration = time.monotonic() - t0
                    record_crawl_success(crawler.get_name(), service.name, duration)
                except Exception:
                    duration = time.monotonic() - t0
                    record_crawl_failure(crawler.get_name(), service.name, duration)

    def score(self, services: list[Service]) -> list[ReadinessScorecard]:
        """Run all checkers against stored crawler results."""
        scorecards: list[ReadinessScorecard] = []
        for service in services:
            crawler_results = self._store.get_all_for_service(service.name)
            scorecard = ReadinessScorecard(service_name=service.name)

            for name, checker in self._checkers.items():
                relevant = [
                    r
                    for r in crawler_results
                    if r.data_source in checker.get_target_data_sources()
                ]
                check_result = checker.run_check(relevant)
                scorecard.check_results[name] = check_result

            scorecard.calculate()
            scorecards.append(scorecard)

        return scorecards
