from sre_readiness.models.scorecard import CrawlerResult
from sre_readiness.models.service import Service

from .base import Crawler


class PlaybookCrawler(Crawler):
    """Checks for runbook/playbook documentation (simulated)."""

    def initialize_clients(self) -> None:
        pass

    def run_crawler(self, service: Service) -> CrawlerResult:
        # Simulate: services with a wiki link are assumed to have playbooks
        has_playbook = bool(service.wiki)
        return CrawlerResult(
            service_name=service.name,
            data_source=self.get_name(),
            found=has_playbook,
            data_dump={
                "playbook_url": service.wiki if has_playbook else "",
                "last_updated": "2025-01-15" if has_playbook else "",
            },
        )

    def get_name(self) -> str:
        return "playbook"
