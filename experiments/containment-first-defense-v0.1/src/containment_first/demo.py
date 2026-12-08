from __future__ import annotations

import json
from pathlib import Path

from .engine import DefenseEngine, LearningState
from .models import Event


def load_events() -> list[Event]:
    project_root = Path(__file__).resolve().parents[2]
    data_path = project_root / "data" / "demo_events.json"
    raw = json.loads(data_path.read_text(encoding="utf-8"))
    return [Event(**item) for item in raw]


def main() -> None:
    project_root = Path(__file__).resolve().parents[2]
    state_path = project_root / "learning_state.json"
    engine = DefenseEngine(LearningState(state_path))

    print("Containment-First Defense v0.1 — simulation only")
    print("=" * 62)

    for event in load_events():
        assessment = engine.assess(event)
        print(f"\nEvent: {event.event_id} / {event.process_name}")
        print(f"Decision: {assessment.decision.value}")
        print(f"Risk score: {assessment.risk_score}")
        print(f"Independent flags: {assessment.independent_flags}")
        for finding in assessment.findings:
            reasons = ", ".join(finding.reasons) if finding.reasons else "none"
            print(
                f"  - {finding.agent:8s} score={finding.score:5.1f} "
                f"flagged={str(finding.flagged):5s} reasons={reasons}"
            )

    print("\nNo real containment action was executed.")


if __name__ == "__main__":
    main()
