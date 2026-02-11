from dataclasses import dataclass

from .enums import WorkloadType


@dataclass
class Service:
    name: str
    team: str
    tier: int
    repo: str
    slack_channel: str = ""
    slack_group: str = ""
    wiki: str = ""
    workload_type: WorkloadType = WorkloadType.SERVICE
