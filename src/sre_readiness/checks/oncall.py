from __future__ import annotations

from sre_readiness.models.scorecard import CheckResult, CrawlerResult

from .base import Checker


class OncallChecker(Checker):
    """Validates on-call rotation setup."""

    def __init__(self) -> None:
        self._weight = 2.0
        self.set_defaults()

    def set_defaults(self) -> None:
        self._min_escalation_levels = 1

    def run_check(self, crawler_results: list[CrawlerResult]) -> CheckResult:
        for result in crawler_results:
            if result.data_source == "oncall":
                if not result.found:
                    return CheckResult(state=0.0, message="No on-call rotation found", weight=self._weight)
                levels = result.data_dump.get("escalation_levels", 0)
                score = 1.0 if levels >= self._min_escalation_levels else 0.5
                return CheckResult(state=score, message=f"On-call rotation with {levels} escalation levels", weight=self._weight)

        return CheckResult(state=0.0, message="No on-call data found", weight=self._weight)

    def get_weight(self) -> float:
        return self._weight

    def get_target_data_sources(self) -> list[str]:
        return ["oncall"]
