from __future__ import annotations

import json
from pathlib import Path

from sre_readiness.models.enums import WorkloadType
from sre_readiness.models.service import Service


class ServiceCatalog:
    """Loads services from a JSON file."""

    def __init__(self, path: str | Path) -> None:
        self._path = Path(path)

    def load(self) -> list[Service]:
        with open(self._path) as f:
            data = json.load(f)

        services: list[Service] = []
        for entry in data.get("services", []):
            wt = entry.get("workload_type", "service")
            services.append(
                Service(
                    name=entry["name"],
                    team=entry.get("team", ""),
                    tier=entry.get("tier", 3),
                    repo=entry.get("repo", ""),
                    slack_channel=entry.get("slack_channel", ""),
                    slack_group=entry.get("slack_group", ""),
                    wiki=entry.get("wiki", ""),
                    workload_type=WorkloadType(wt),
                )
            )
        return services
