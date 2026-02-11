from __future__ import annotations

from sre_readiness.models.scorecard import CheckResult, CrawlerResult

from .base import Checker


class PlaybookChecker(Checker):
    """Validates playbook/runbook exists."""

    def __init__(self) -> None:
        self._weight = 1.5
        self.set_defaults()

    def set_defaults(self) -> None:
        pass

    def run_check(self, crawler_results: list[CrawlerResult]) -> CheckResult:
        for result in crawler_results:
            if result.data_source == "playbook":
                if not result.found:
                    return CheckResult(state=0.0, message="No playbook found", weight=self._weight)
                return CheckResult(state=1.0, message="Playbook found", weight=self._weight)

        return CheckResult(state=0.0, message="No playbook data found", weight=self._weight)

    def get_weight(self) -> float:
        return self._weight

    def get_target_data_sources(self) -> list[str]:
        return ["playbook"]
