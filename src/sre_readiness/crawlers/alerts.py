from sre_readiness.models.scorecard import CrawlerResult
from sre_readiness.models.service import Service

from .base import Crawler


class AlertsCrawler(Crawler):
    """Checks for alert rule configuration (simulated)."""

    def initialize_clients(self) -> None:
        pass

    def run_crawler(self, service: Service) -> CrawlerResult:
        # Simulate: tier-1 and tier-2 services are assumed to have alerts configured
        has_alerts = service.tier <= 2
        return CrawlerResult(
            service_name=service.name,
            data_source=self.get_name(),
            found=has_alerts,
            data_dump={
                "alert_rules": [
                    {"name": "HighErrorRate", "severity": "critical"},
                    {"name": "HighLatency", "severity": "warning"},
                ]
                if has_alerts
                else [],
            },
        )

    def get_name(self) -> str:
        return "alerts"
