from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from .agents import Agent, AuthAgent, FileAgent, NetworkAgent, ProcessAgent
from .models import Assessment, Decision, Event


class LearningState:
    """Small bounded reliability weights. No self-modifying code."""

    def __init__(self, path: str | Path = "learning_state.json") -> None:
        self.path = Path(path)
        self.weights = {
            "process": 1.0,
            "network": 1.0,
            "auth": 1.0,
            "file": 1.0,
        }
        if self.path.exists():
            try:
                loaded = json.loads(self.path.read_text(encoding="utf-8"))
                for key in self.weights:
                    if key in loaded:
                        self.weights[key] = self._clamp(float(loaded[key]))
            except (OSError, ValueError, TypeError):
                pass

    @staticmethod
    def _clamp(value: float) -> float:
        return max(0.80, min(1.20, value))

    def update(self, assessment: Assessment, outcome: str) -> None:
        if outcome not in {"attack", "benign"}:
            raise ValueError("outcome must be 'attack' or 'benign'")

        for finding in assessment.findings:
            was_helpful = (outcome == "attack" and finding.flagged) or (
                outcome == "benign" and not finding.flagged
            )
            delta = 0.02 if was_helpful else -0.02
            self.weights[finding.agent] = self._clamp(
                self.weights[finding.agent] + delta
            )
        self.path.write_text(
            json.dumps(self.weights, ensure_ascii=False, indent=2), encoding="utf-8"
        )


class DefenseEngine:
    def __init__(
        self,
        learning: LearningState | None = None,
        agents: list[Agent] | None = None,
    ) -> None:
        self.learning = learning or LearningState()
        self.agents = agents or [
            ProcessAgent(),
            NetworkAgent(),
            AuthAgent(),
            FileAgent(),
        ]

    def assess(self, event: Event) -> Assessment:
        findings = [agent.inspect(event) for agent in self.agents]
        weighted_scores = [
            f.score * self.learning.weights.get(f.agent, 1.0) for f in findings
        ]
        risk_score = round(sum(weighted_scores) / len(weighted_scores), 1)
        flags = sum(1 for f in findings if f.flagged)

        # Containment-first, but only when independent evidence agrees.
        if flags >= 3 and risk_score >= 45:
            decision = Decision.CONTAIN_SIMULATED
        elif flags >= 2 or risk_score >= 30:
            decision = Decision.WATCH
        else:
            decision = Decision.ALLOW

        return Assessment(
            event_id=event.event_id,
            decision=decision,
            risk_score=risk_score,
            independent_flags=flags,
            findings=findings,
        )

    @staticmethod
    def to_log_dict(assessment: Assessment) -> dict:
        data = asdict(assessment)
        data["decision"] = assessment.decision.value
        return data
