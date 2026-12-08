from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class Decision(str, Enum):
    ALLOW = "ALLOW"
    WATCH = "WATCH"
    CONTAIN_SIMULATED = "CONTAIN_SIMULATED"


@dataclass(slots=True)
class Event:
    event_id: str
    process_name: str
    process_signed: bool = True
    unknown_parent: bool = False
    outbound_connections: int = 0
    suspicious_destination: bool = False
    login_failures: int = 0
    impossible_travel: bool = False
    protected_files_changed: int = 0
    rapid_file_changes: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class AgentFinding:
    agent: str
    score: float
    flagged: bool
    reasons: list[str]


@dataclass(slots=True)
class Assessment:
    event_id: str
    decision: Decision
    risk_score: float
    independent_flags: int
    findings: list[AgentFinding]
