from __future__ import annotations

from sre_readiness.crawlers.alerts import AlertsCrawler
from sre_readiness.crawlers.dashboard import DashboardCrawler
from sre_readiness.crawlers.inventory import InventoryCrawler
from sre_readiness.crawlers.oncall import OncallCrawler
from sre_readiness.crawlers.playbook import PlaybookCrawler
from sre_readiness.crawlers.synthetic_monitoring import SyntheticMonitoringCrawler
from sre_readiness.models.enums import WorkloadType
from sre_readiness.models.service import Service


def _make_service(**overrides) -> Service:
    defaults = {
        "name": "test-svc",
        "team": "platform",
        "tier": 1,
        "repo": "https://github.com/acme/test-svc",
        "slack_channel": "#platform-oncall",
        "slack_group": "@platform-t1",
        "wiki": "https://wiki.internal/test-svc",
        "workload_type": WorkloadType.SERVICE,
    }
    defaults.update(overrides)
    return Service(**defaults)


class TestInventoryCrawler:
    def test_found_when_metadata_present(self):
        crawler = InventoryCrawler()
        result = crawler.run_crawler(_make_service())
        assert result.found is True
        assert result.data_source == "inventory"
        assert result.data_dump["team"] == "platform"

    def test_not_found_when_metadata_missing(self):
        crawler = InventoryCrawler()
        result = crawler.run_crawler(_make_service(team="", repo=""))
        assert result.found is False


class TestDashboardCrawler:
    def test_found_when_wiki_present(self):
        crawler = DashboardCrawler()
        result = crawler.run_crawler(_make_service())
        assert result.found is True
        assert result.data_dump["panel_count"] == 8

    def test_not_found_when_no_wiki(self):
        crawler = DashboardCrawler()
        result = crawler.run_crawler(_make_service(wiki=""))
        assert result.found is False


class TestAlertsCrawler:
    def test_found_for_tier_1(self):
        crawler = AlertsCrawler()
        result = crawler.run_crawler(_make_service(tier=1))
        assert result.found is True
        assert len(result.data_dump["alert_rules"]) == 2

    def test_not_found_for_tier_3(self):
        crawler = AlertsCrawler()
        result = crawler.run_crawler(_make_service(tier=3))
        assert result.found is False


class TestOncallCrawler:
    def test_found_when_slack_channel_present(self):
        crawler = OncallCrawler()
        result = crawler.run_crawler(_make_service())
        assert result.found is True

    def test_not_found_when_no_slack_channel(self):
        crawler = OncallCrawler()
        result = crawler.run_crawler(_make_service(slack_channel=""))
        assert result.found is False


class TestPlaybookCrawler:
    def test_found_when_wiki_present(self):
        crawler = PlaybookCrawler()
        result = crawler.run_crawler(_make_service())
        assert result.found is True

    def test_not_found_when_no_wiki(self):
        crawler = PlaybookCrawler()
        result = crawler.run_crawler(_make_service(wiki=""))
        assert result.found is False


class TestSyntheticMonitoringCrawler:
    def test_found_for_tier_1(self):
        crawler = SyntheticMonitoringCrawler()
        result = crawler.run_crawler(_make_service(tier=1))
        assert result.found is True
        assert result.data_source == "synthetic_monitoring"
        assert "covered" in result.data_dump
        assert "total" in result.data_dump
        covered_val = result.data_dump["covered"]["data"]["result"][0]["value"][1]
        total_val = result.data_dump["total"]["data"]["result"][0]["value"][1]
        assert int(covered_val) <= int(total_val)

    def test_not_found_for_tier_3(self):
        crawler = SyntheticMonitoringCrawler()
        result = crawler.run_crawler(_make_service(tier=3))
        assert result.found is False
