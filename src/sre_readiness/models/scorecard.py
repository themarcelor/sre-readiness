from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from .enums import ReadinessStatus


@dataclass
class CrawlerResult:
    service_name: str
    data_source: str
    found: bool
    data_dump: dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass
class CheckResult:
    state: float  # 0.0 - 1.0
    message: str
    weight: float
    weighted_score: float = 0.0

    def __post_init__(self) -> None:
        self.weighted_score = self.state * self.weight


@dataclass
class ReadinessScorecard:
    service_name: str
    check_results: dict[str, CheckResult] = field(default_factory=dict)
    total_score: float = 0.0
    max_score: float = 0.0
    percent_score: float = 0.0
    status: ReadinessStatus = ReadinessStatus.ZERO

    def calculate(self) -> None:
        self.total_score = sum(r.weighted_score for r in self.check_results.values())
        self.max_score = sum(r.weight for r in self.check_results.values())
        if self.max_score > 0:
            self.percent_score = (self.total_score / self.max_score) * 100
        else:
            self.percent_score = 0.0
        self.status = self._grade()

    def _grade(self) -> ReadinessStatus:
        if self.percent_score == 100.0:
            return ReadinessStatus.PERFECT
        if self.percent_score >= 80.0:
            return ReadinessStatus.GOOD
        if self.percent_score > 0.0:
            return ReadinessStatus.NEEDS_WORK
        return ReadinessStatus.ZERO
