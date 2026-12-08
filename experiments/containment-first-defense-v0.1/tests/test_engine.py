from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from containment_first.engine import DefenseEngine, LearningState
from containment_first.models import Decision, Event


class DefenseEngineTests(unittest.TestCase):
    def make_engine(self) -> DefenseEngine:
        tempdir = tempfile.TemporaryDirectory()
        self.addCleanup(tempdir.cleanup)
        state = LearningState(Path(tempdir.name) / "state.json")
        return DefenseEngine(state)

    def test_normal_event_is_allowed(self) -> None:
        event = Event(event_id="normal", process_name="browser.exe")
        result = self.make_engine().assess(event)
        self.assertEqual(result.decision, Decision.ALLOW)

    def test_single_agent_is_not_enough_for_containment(self) -> None:
        event = Event(
            event_id="single-signal",
            process_name="app.exe",
            login_failures=12,
            impossible_travel=True,
        )
        result = self.make_engine().assess(event)
        self.assertNotEqual(result.decision, Decision.CONTAIN_SIMULATED)

    def test_multiple_independent_agents_can_trigger_containment(self) -> None:
        event = Event(
            event_id="multi-signal",
            process_name="unknown.exe",
            process_signed=False,
            unknown_parent=True,
            outbound_connections=50,
            suspicious_destination=True,
            login_failures=10,
            impossible_travel=True,
            protected_files_changed=8,
            rapid_file_changes=True,
        )
        result = self.make_engine().assess(event)
        self.assertEqual(result.decision, Decision.CONTAIN_SIMULATED)
        self.assertGreaterEqual(result.independent_flags, 3)

    def test_learning_weights_stay_bounded(self) -> None:
        engine = self.make_engine()
        event = Event(
            event_id="repeat",
            process_name="unsigned.exe",
            process_signed=False,
            unknown_parent=True,
        )
        assessment = engine.assess(event)
        for _ in range(100):
            engine.learning.update(assessment, "attack")
        self.assertLessEqual(engine.learning.weights["process"], 1.20)
        self.assertGreaterEqual(engine.learning.weights["network"], 0.80)


if __name__ == "__main__":
    unittest.main()
