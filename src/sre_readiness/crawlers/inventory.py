from sre_readiness.models.scorecard import CrawlerResult
from sre_readiness.models.service import Service

from .base import Crawler


class InventoryCrawler(Crawler):
    """Serializes service catalog metadata into a CrawlerResult."""

    def initialize_clients(self) -> None:
        pass

    def run_crawler(self, service: Service) -> CrawlerResult:
        has_metadata = bool(service.team and service.repo)
        return CrawlerResult(
            service_name=service.name,
            data_source=self.get_name(),
            found=has_metadata,
            data_dump={
                "team": service.team,
                "tier": service.tier,
                "repo": service.repo,
                "slack_channel": service.slack_channel,
                "slack_group": service.slack_group,
                "wiki": service.wiki,
                "workload_type": service.workload_type.value,
            },
        )

    def get_name(self) -> str:
        return "inventory"
