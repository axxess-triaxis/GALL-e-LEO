"""Run each distinct agent on the bundled demo week, as the platform does.

A strategy that raises does not fail the run: the platform falls back to its default ranking and only
agent.log shows it. So the log is checked as well as the exit code.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FALLBACKS = ("choose_action raised", "could not be imported", "not legal now")


@pytest.mark.parametrize("agent", ["agent", "agent_baseline", "agent_full", "agent_unified"])
def test_demo_week_runs_without_a_silent_fallback(agent, tmp_path):
    run = subprocess.run(
        [sys.executable, "local_runner.py", "--scenario", "scenarios/demo-week",
         "--agent", f"{agent}/minimal_agent.py", "--wallclock", "300", "--out", str(tmp_path)],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=400,
    )
    assert run.returncode == 0, run.stdout[-2000:] + run.stderr[-2000:]
    log = (tmp_path / "agent.log").read_text(encoding="utf-8", errors="replace")
    assert not [marker for marker in FALLBACKS if marker in log], log[-2000:]
    assert json.loads((tmp_path / "score_report.json").read_text(encoding="utf-8"))
    assert len((tmp_path / "decisions.csv").read_text(encoding="utf-8").splitlines()) > 1
