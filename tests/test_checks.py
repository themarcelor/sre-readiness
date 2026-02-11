from __future__ import annotations

from sre_readiness.checks.alerts import AlertsChecker
from sre_readiness.checks.dashboard import DashboardChecker
from sre_readiness.checks.inventory import InventoryChecker
from sre_readiness.checks.oncall import OncallChecker
from sre_readiness.checks.playbook import PlaybookChecker
from sre_readiness.checks.synthetic_monitoring import SyntheticMonitoringChecker
from sre_readiness.models.scorecard import CrawlerResult


def _make_result(data_source: str, found: bool, data_dump: dict | None = None) -> CrawlerResult:
    return CrawlerResult(
        service_name="test-svc",
        data_source=data_source,
        found=found,
        data_dump=data_dump or {},
    )


class TestInventoryChecker:
    def test_full_score_when_all_fields_present(self):
        result = _make_result("inventory", True, {
            "team": "x", "repo": "y", "tier": 1,
            "slack_channel": "#x-oncall", "slack_group": "@x-t1",
        })
        check = InventoryChecker().run_check([result])
        assert check.state == 1.0

    def test_partial_score_when_fields_missing(self):
        result = _make_result("inventory", True, {
            "team": "x", "repo": "y", "tier": 1,
            "slack_channel": "#x-oncall", "slack_group": "",
        })
        check = InventoryChecker().run_check([result])
        assert 0.0 < check.state < 1.0

    def test_zero_when_no_data(self):
        check = InventoryChecker().run_check([])
        assert check.state == 0.0


class TestDashboardChecker:
    def test_pass_when_dashboard_found(self):
        result = _make_result("dashboard", True, {"panel_count": 5})
        check = DashboardChecker().run_check([result])
        assert check.state == 1.0

    def test_fail_when_not_found(self):
        result = _make_result("dashboard", False)
        check = DashboardChecker().run_check([result])
        assert check.state == 0.0


class TestAlertsChecker:
    def test_pass_when_alerts_configured(self):
        result = _make_result("alerts", True, {"alert_rules": [{"name": "test"}]})
        check = AlertsChecker().run_check([result])
        assert check.state == 1.0

    def test_fail_when_no_alerts(self):
        result = _make_result("alerts", False, {"alert_rules": []})
        check = AlertsChecker().run_check([result])
        assert check.state == 0.0


class TestOncallChecker:
    def test_pass_when_oncall_found(self):
        result = _make_result("oncall", True, {"escalation_levels": 2})
        check = OncallChecker().run_check([result])
        assert check.state == 1.0

    def test_fail_when_not_found(self):
        result = _make_result("oncall", False)
        check = OncallChecker().run_check([result])
        assert check.state == 0.0


class TestPlaybookChecker:
    def test_pass_when_playbook_found(self):
        result = _make_result("playbook", True, {"playbook_url": "https://x"})
        check = PlaybookChecker().run_check([result])
        assert check.state == 1.0

    def test_fail_when_not_found(self):
        result = _make_result("playbook", False)
        check = PlaybookChecker().run_check([result])
        assert check.state == 0.0


def _prom_response(metric_name: str, value: int) -> dict:
    """Build a minimal Prometheus instant-query response."""
    return {
        "status": "success",
        "data": {
            "resultType": "vector",
            "result": [
                {
                    "metric": {"__name__": metric_name, "service_name": "test-svc"},
                    "value": [1700000000, str(value)],
                }
            ],
        },
    }


class TestSyntheticMonitoringChecker:
    def test_full_coverage(self):
        result = _make_result(
            "synthetic_monitoring",
            True,
            {
                "covered": _prom_response("api_monitor_covered_endpoints", 10),
                "total": _prom_response("api_monitor_total_endpoints", 10),
            },
        )
        check = SyntheticMonitoringChecker().run_check([result])
        assert check.state == 1.0

    def test_partial_coverage(self):
        result = _make_result(
            "synthetic_monitoring",
            True,
            {
                "covered": _prom_response("api_monitor_covered_endpoints", 7),
                "total": _prom_response("api_monitor_total_endpoints", 10),
            },
        )
        check = SyntheticMonitoringChecker().run_check([result])
        assert check.state == 0.7

    def test_zero_when_total_is_zero(self):
        empty = {"status": "success", "data": {"resultType": "vector", "result": []}}
        result = _make_result(
            "synthetic_monitoring",
            True,
            {"covered": empty, "total": empty},
        )
        check = SyntheticMonitoringChecker().run_check([result])
        assert check.state == 0.0

    def test_fail_when_not_found(self):
        result = _make_result("synthetic_monitoring", False)
        check = SyntheticMonitoringChecker().run_check([result])
        assert check.state == 0.0
