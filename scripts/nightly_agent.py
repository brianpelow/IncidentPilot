"""Nightly agent — automated maintenance for IncidentPilot."""

from __future__ import annotations

import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

REPO_ROOT = Path(__file__).parent.parent


def run_mock_workflow() -> None:
    """Run a mock incident workflow and save the output."""
    from incidentpilot.agents.coordinator import run_incident_workflow
    from incidentpilot.core.config import PilotConfig
    from incidentpilot.models.incident import Incident

    config = PilotConfig()
    incident = Incident(
        id="NIGHTLY-TEST",
        title="Nightly agent test — payment latency spike",
        service="payments-service",
        description="Automated nightly workflow validation",
    )

    response = run_incident_workflow(incident, config)

    out = REPO_ROOT / "docs" / "nightly-workflow-sample.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(response.model_dump(), indent=2))
    print(
        "[agent] Mock workflow complete — severity: "
        f"{response.triage.severity if response.triage else 'unknown'} -> {out}"
    )


if __name__ == "__main__":
    print(f"[agent] Starting nightly agent - {date.today().isoformat()}")
    run_mock_workflow()
    print("[agent] Done.")
