from __future__ import annotations

from sre_readiness.models.scorecard import CheckResult, CrawlerResult

from .base import Checker


class DashboardChecker(Checker):
    """Validates monitoring dashboard presence."""

    def __init__(self) -> None:
        self._weight = 2.0
        self.set_defaults()

    def set_defaults(self) -> None:
        self._min_panels = 1

    def run_check(self, crawler_results: list[CrawlerResult]) -> CheckResult:
        for result in crawler_results:
            if result.data_source == "dashboard":
                if not result.found:
                    return CheckResult(state=0.0, message="No dashboard found", weight=self._weight)
                panels = result.data_dump.get("panel_count", 0)
                score = 1.0 if panels >= self._min_panels else 0.5
                return CheckResult(state=score, message=f"Dashboard found with {panels} panels", weight=self._weight)

        return CheckResult(state=0.0, message="No dashboard data found", weight=self._weight)

    def get_weight(self) -> float:
        return self._weight

    def get_target_data_sources(self) -> list[str]:
        return ["dashboard"]
