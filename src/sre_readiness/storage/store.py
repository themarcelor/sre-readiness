from __future__ import annotations

from abc import ABC, abstractmethod

from sre_readiness.models.scorecard import CrawlerResult


class Store(ABC):
    @abstractmethod
    def save(self, result: CrawlerResult) -> None: ...

    @abstractmethod
    def get(self, service_name: str, data_source: str) -> CrawlerResult | None: ...

    @abstractmethod
    def get_all_for_service(self, service_name: str) -> list[CrawlerResult]: ...


class InMemoryStore(Store):
    def __init__(self) -> None:
        self._data: dict[str, dict[str, CrawlerResult]] = {}

    def save(self, result: CrawlerResult) -> None:
        self._data.setdefault(result.service_name, {})[result.data_source] = result

    def get(self, service_name: str, data_source: str) -> CrawlerResult | None:
        return self._data.get(service_name, {}).get(data_source)

    def get_all_for_service(self, service_name: str) -> list[CrawlerResult]:
        return list(self._data.get(service_name, {}).values())
