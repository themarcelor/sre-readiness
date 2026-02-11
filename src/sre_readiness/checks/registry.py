from __future__ import annotations

from .alerts import AlertsChecker
from .base import Checker
from .dashboard import DashboardChecker
from .inventory import InventoryChecker
from .oncall import OncallChecker
from .playbook import PlaybookChecker
from .synthetic_monitoring import SyntheticMonitoringChecker

CHECKERS: dict[str, Checker] = {
    "inventory": InventoryChecker(),
    "dashboard": DashboardChecker(),
    "alerts": AlertsChecker(),
    "oncall": OncallChecker(),
    "playbook": PlaybookChecker(),
    "synthetic_monitoring": SyntheticMonitoringChecker(),
}
