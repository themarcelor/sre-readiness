from enum import Enum


class ReadinessStatus(Enum):
    PERFECT = "Perfect"
    GOOD = "Good"
    NEEDS_WORK = "NeedsWork"
    ZERO = "Zero"


class WorkloadType(Enum):
    SERVICE = "service"
    BATCH = "batch"
    LIBRARY = "library"
