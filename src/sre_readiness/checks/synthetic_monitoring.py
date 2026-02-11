from __future__ import annotations

from sre_readiness.models.scorecard import CheckResult, CrawlerResult

from .base import Checker


class SyntheticMonitoringChecker(Checker):
    """Scores services based on synthetic monitoring endpoint coverage.

    Reads the raw Prometheus responses for api_monitor_covered_endpoints and
    api_monitor_total_endpoints, then computes score = covered / total.
    """

    def __init__(self) -> None:
        self._weight = 2.0
        self.set_defaults()

    def set_defaults(self) -> None:
        pass

    def run_check(self, crawler_results: list[CrawlerResult]) -> CheckResult:
        for result in crawler_results:
            if result.data_source == "synthetic_monitoring":
                if not result.found:
                    return CheckResult(
                        state=0.0,
                        message="No synthetic monitoring data",
                        weight=self._weight,
                    )

                covered = self._extract_value(result.data_dump.get("covered", {}))
                total = self._extract_value(result.data_dump.get("total", {}))

                if total == 0:
                    return CheckResult(
                        state=0.0,
                        message="Total endpoints is 0",
                        weight=self._weight,
                    )

                score = covered / total
                return CheckResult(
                    state=score,
                    message=f"{covered}/{total} endpoints covered ({score:.0%})",
                    weight=self._weight,
                )

        return CheckResult(
            state=0.0,
            message="No synthetic monitoring data found",
            weight=self._weight,
        )

    def get_weight(self) -> float:
        return self._weight

    def get_target_data_sources(self) -> list[str]:
        return ["synthetic_monitoring"]

    @staticmethod
    def _extract_value(prometheus_response: dict) -> float:
        """Pull the scalar value from a raw Prometheus instant-query response."""
        results = prometheus_response.get("data", {}).get("result", [])
        if not results:
            return 0.0
        try:
            return float(results[0]["value"][1])
        except (KeyError, IndexError, ValueError, TypeError):
            return 0.0
