from sre_readiness.models.scorecard import CrawlerResult
from sre_readiness.models.service import Service

from .base import Crawler


class DashboardCrawler(Crawler):
    """Checks for monitoring dashboards (simulated)."""

    def initialize_clients(self) -> None:
        pass

    def run_crawler(self, service: Service) -> CrawlerResult:
        # Simulate: services with a wiki link are assumed to have dashboards
        has_dashboard = bool(service.wiki)
        return CrawlerResult(
            service_name=service.name,
            data_source=self.get_name(),
            found=has_dashboard,
            data_dump={
                "dashboard_url": f"https://monitoring.internal/d/{service.name}" if has_dashboard else "",
                "panel_count": 8 if has_dashboard else 0,
            },
        )

    def get_name(self) -> str:
        return "dashboard"
