from __future__ import annotations

from abc import ABC, abstractmethod

from sre_readiness.models.scorecard import CheckResult, CrawlerResult


class Checker(ABC):
    @abstractmethod
    def set_defaults(self) -> None: ...

    @abstractmethod
    def run_check(self, crawler_results: list[CrawlerResult]) -> CheckResult: ...

    @abstractmethod
    def get_weight(self) -> float: ...

    @abstractmethod
    def get_target_data_sources(self) -> list[str]: ...
