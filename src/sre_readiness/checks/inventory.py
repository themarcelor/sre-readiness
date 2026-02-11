from __future__ import annotations

from sre_readiness.models.scorecard import CheckResult, CrawlerResult

from .base import Checker


class InventoryChecker(Checker):
    """Validates service metadata completeness."""

    def __init__(self) -> None:
        self._weight = 1.0
        self.set_defaults()

    def set_defaults(self) -> None:
        self._required_fields = ["team", "repo", "tier", "slack_channel", "slack_group"]

    def run_check(self, crawler_results: list[CrawlerResult]) -> CheckResult:
        for result in crawler_results:
            if result.data_source == "inventory":
                present = sum(
                    1 for f in self._required_fields if result.data_dump.get(f)
                )
                total = len(self._required_fields)
                score = present / total if total > 0 else 0.0
                msg = f"{present}/{total} required fields present"
                return CheckResult(state=score, message=msg, weight=self._weight)

        return CheckResult(state=0.0, message="No inventory data found", weight=self._weight)

    def get_weight(self) -> float:
        return self._weight

    def get_target_data_sources(self) -> list[str]:
        return ["inventory"]
