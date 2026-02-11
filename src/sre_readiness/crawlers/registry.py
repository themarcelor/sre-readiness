from __future__ import annotations

from .alerts import AlertsCrawler
from .base import Crawler
from .dashboard import DashboardCrawler
from .inventory import InventoryCrawler
from .oncall import OncallCrawler
from .playbook import PlaybookCrawler
from .synthetic_monitoring import SyntheticMonitoringCrawler

CRAWLERS: dict[str, Crawler] = {
    "inventory": InventoryCrawler(),
    "dashboard": DashboardCrawler(),
    "alerts": AlertsCrawler(),
    "oncall": OncallCrawler(),
    "playbook": PlaybookCrawler(),
    "synthetic_monitoring": SyntheticMonitoringCrawler(),
}
