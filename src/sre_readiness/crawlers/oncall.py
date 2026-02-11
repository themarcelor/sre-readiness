from sre_readiness.models.scorecard import CrawlerResult
from sre_readiness.models.service import Service

from .base import Crawler


class OncallCrawler(Crawler):
    """Checks for on-call rotation setup (simulated)."""

    def initialize_clients(self) -> None:
        pass

    def run_crawler(self, service: Service) -> CrawlerResult:
        # Simulate: services with a slack_channel are assumed to have on-call
        has_oncall = bool(service.slack_channel)
        return CrawlerResult(
            service_name=service.name,
            data_source=self.get_name(),
            found=has_oncall,
            data_dump={
                "rotation_name": f"{service.team}-oncall" if has_oncall else "",
                "escalation_levels": 2 if has_oncall else 0,
            },
        )

    def get_name(self) -> str:
        return "oncall"
