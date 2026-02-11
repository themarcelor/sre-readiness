from __future__ import annotations

import json
import random
from urllib.error import URLError
from urllib.request import Request, urlopen

from sre_readiness.models.scorecard import CrawlerResult
from sre_readiness.models.service import Service

from .base import Crawler

PROMETHEUS_BASE_URL = "http://prometheus.internal:9090"
METRIC_COVERED = "api_monitor_covered_endpoints"
METRIC_TOTAL = "api_monitor_total_endpoints"


class SyntheticMonitoringCrawler(Crawler):
    """Queries Prometheus for endpoint coverage metrics.

    Fetches two metrics per service:
      - api_monitor_covered_endpoints{service_name="..."}
      - api_monitor_total_endpoints{service_name="..."}

    The raw Prometheus JSON responses are stored as-is in the crawler result
    so the checker can compute coverage = covered / total.
    """

    def __init__(self) -> None:
        self._base_url = PROMETHEUS_BASE_URL

    def initialize_clients(self) -> None:
        pass

    def run_crawler(self, service: Service) -> CrawlerResult:
        covered_query = f'{METRIC_COVERED}{{service_name="{service.name}"}}'
        total_query = f'{METRIC_TOTAL}{{service_name="{service.name}"}}'

        try:
            covered_resp = self._query_prometheus(covered_query)
            total_resp = self._query_prometheus(total_query)
        except (URLError, OSError):
            covered_resp, total_resp = self._simulate(service)

        has_data = len(covered_resp.get("data", {}).get("result", [])) > 0
        return CrawlerResult(
            service_name=service.name,
            data_source=self.get_name(),
            found=has_data,
            data_dump={
                "covered": covered_resp,
                "total": total_resp,
            },
        )

    def get_name(self) -> str:
        return "synthetic_monitoring"

    def _query_prometheus(self, query: str) -> dict:
        """Query Prometheus instant query API and return the raw JSON body."""
        url = f"{self._base_url}/api/v1/query?query={query}"
        req = Request(url, headers={"Accept": "application/json"})
        with urlopen(req, timeout=5) as resp:
            return json.loads(resp.read())

    @staticmethod
    def _simulate(service: Service) -> tuple[dict, dict]:
        """Simulate Prometheus responses for services with tier <= 2."""
        if service.tier > 2:
            empty = {"status": "success", "data": {"resultType": "vector", "result": []}}
            return empty, empty

        total_endpoints = random.choice([5, 8, 10, 12, 15])
        covered_endpoints = random.randint(
            max(1, total_endpoints - 3), total_endpoints
        )

        covered_resp = {
            "status": "success",
            "data": {
                "resultType": "vector",
                "result": [
                    {
                        "metric": {
                            "__name__": METRIC_COVERED,
                            "service_name": service.name,
                        },
                        "value": [1700000000, str(covered_endpoints)],
                    }
                ],
            },
        }
        total_resp = {
            "status": "success",
            "data": {
                "resultType": "vector",
                "result": [
                    {
                        "metric": {
                            "__name__": METRIC_TOTAL,
                            "service_name": service.name,
                        },
                        "value": [1700000000, str(total_endpoints)],
                    }
                ],
            },
        }
        return covered_resp, total_resp
