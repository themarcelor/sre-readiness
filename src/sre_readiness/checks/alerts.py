from __future__ import annotations

from sre_readiness.models.scorecard import CheckResult, CrawlerResult

from .base import Checker


class AlertsChecker(Checker):
    """Validates alert configuration."""

    def __init__(self) -> None:
        self._weight = 2.0
        self.set_defaults()

    def set_defaults(self) -> None:
        self._min_rules = 1

    def run_check(self, crawler_results: list[CrawlerResult]) -> CheckResult:
        for result in crawler_results:
            if result.data_source == "alerts":
                if not result.found:
                    return CheckResult(state=0.0, message="No alerts configured", weight=self._weight)
                rules = result.data_dump.get("alert_rules", [])
                score = 1.0 if len(rules) >= self._min_rules else 0.5
                return CheckResult(state=score, message=f"{len(rules)} alert rules configured", weight=self._weight)

        return CheckResult(state=0.0, message="No alert data found", weight=self._weight)

    def get_weight(self) -> float:
        return self._weight

    def get_target_data_sources(self) -> list[str]:
        return ["alerts"]
