from __future__ import annotations

from abc import ABC, abstractmethod

from sre_readiness.models.scorecard import CrawlerResult
from sre_readiness.models.service import Service


class Crawler(ABC):
    @abstractmethod
    def initialize_clients(self) -> None: ...

    @abstractmethod
    def run_crawler(self, service: Service) -> CrawlerResult: ...

    @abstractmethod
    def get_name(self) -> str: ...
