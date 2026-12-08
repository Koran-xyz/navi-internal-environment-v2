from __future__ import annotations

from abc import ABC, abstractmethod

from .models import AgentFinding, Event


class Agent(ABC):
    name: str

    @abstractmethod
    def inspect(self, event: Event) -> AgentFinding:
        raise NotImplementedError


class ProcessAgent(Agent):
    name = "process"

    def inspect(self, event: Event) -> AgentFinding:
        score = 0.0
        reasons: list[str] = []
        if not event.process_signed:
            score += 35
            reasons.append("unsigned process")
        if event.unknown_parent:
            score += 35
            reasons.append("unknown parent process")
        return AgentFinding(self.name, min(score, 100), score >= 40, reasons)


class NetworkAgent(Agent):
    name = "network"

    def inspect(self, event: Event) -> AgentFinding:
        score = 0.0
        reasons: list[str] = []
        if event.outbound_connections >= 25:
            score += 30
            reasons.append("unusually high outbound connection count")
        if event.suspicious_destination:
            score += 55
            reasons.append("destination marked suspicious in test data")
        return AgentFinding(self.name, min(score, 100), score >= 40, reasons)


class AuthAgent(Agent):
    name = "auth"

    def inspect(self, event: Event) -> AgentFinding:
        score = 0.0
        reasons: list[str] = []
        if event.login_failures >= 5:
            score += 45
            reasons.append("repeated login failures")
        if event.impossible_travel:
            score += 45
            reasons.append("impossible-travel style authentication anomaly")
        return AgentFinding(self.name, min(score, 100), score >= 40, reasons)


class FileAgent(Agent):
    name = "file"

    def inspect(self, event: Event) -> AgentFinding:
        score = 0.0
        reasons: list[str] = []
        if event.protected_files_changed >= 3:
            score += 45
            reasons.append("multiple protected files changed")
        if event.rapid_file_changes:
            score += 40
            reasons.append("rapid file change pattern")
        return AgentFinding(self.name, min(score, 100), score >= 40, reasons)
