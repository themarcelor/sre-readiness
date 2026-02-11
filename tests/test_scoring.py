from __future__ import annotations

from sre_readiness.checks.registry import CHECKERS
from sre_readiness.crawlers.registry import CRAWLERS
from sre_readiness.models.enums import ReadinessStatus, WorkloadType
from sre_readiness.models.scorecard import ReadinessScorecard
from sre_readiness.models.service import Service
from sre_readiness.scoring.engine import ScoreEngine
from sre_readiness.storage.store import InMemoryStore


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


class TestScoreEngine:
    def test_crawl_populates_store(self):
        store = InMemoryStore()
        engine = ScoreEngine(crawlers=CRAWLERS, checkers=CHECKERS, store=store)
        services = [_make_service()]
        engine.crawl(services)
        results = store.get_all_for_service("test-svc")
        assert len(results) == len(CRAWLERS)

    def test_score_returns_scorecards(self):
        store = InMemoryStore()
        engine = ScoreEngine(crawlers=CRAWLERS, checkers=CHECKERS, store=store)
        services = [_make_service()]
        engine.crawl(services)
        scorecards = engine.score(services)
        assert len(scorecards) == 1
        assert scorecards[0].service_name == "test-svc"
        assert len(scorecards[0].check_results) == len(CHECKERS)

    def test_perfect_service_gets_perfect_status(self):
        from sre_readiness.models.scorecard import CrawlerResult

        store = InMemoryStore()
        engine = ScoreEngine(crawlers=CRAWLERS, checkers=CHECKERS, store=store)
        services = [_make_service()]
        engine.crawl(services)
        # Override the random synthetic_monitoring result with full coverage
        prom = lambda v: {"status": "success", "data": {"resultType": "vector", "result": [{"metric": {}, "value": [0, str(v)]}]}}
        store.save(CrawlerResult(
            service_name="test-svc",
            data_source="synthetic_monitoring",
            found=True,
            data_dump={"covered": prom(10), "total": prom(10)},
        ))
        scorecards = engine.score(services)
        assert scorecards[0].status == ReadinessStatus.PERFECT
        assert scorecards[0].percent_score == 100.0

    def test_incomplete_service_gets_lower_score(self):
        store = InMemoryStore()
        engine = ScoreEngine(crawlers=CRAWLERS, checkers=CHECKERS, store=store)
        services = [_make_service(wiki="", slack_channel="", tier=3)]
        engine.crawl(services)
        scorecards = engine.score(services)
        assert scorecards[0].percent_score < 100.0
        assert scorecards[0].status != ReadinessStatus.PERFECT


class TestReadinessScorecard:
    def test_grade_perfect(self):
        sc = ReadinessScorecard(service_name="x")
        sc.percent_score = 100.0
        assert sc._grade() == ReadinessStatus.PERFECT

    def test_grade_good(self):
        sc = ReadinessScorecard(service_name="x")
        sc.percent_score = 85.0
        assert sc._grade() == ReadinessStatus.GOOD

    def test_grade_needs_work(self):
        sc = ReadinessScorecard(service_name="x")
        sc.percent_score = 40.0
        assert sc._grade() == ReadinessStatus.NEEDS_WORK

    def test_grade_zero(self):
        sc = ReadinessScorecard(service_name="x")
        sc.percent_score = 0.0
        assert sc._grade() == ReadinessStatus.ZERO
