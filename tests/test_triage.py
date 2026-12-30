"""Tests for triage agent."""

import json

from incidentpilot.agents.coordinator import run_incident_workflow
from incidentpilot.agents.triage import triage_incident
from incidentpilot.core.config import PilotConfig
from incidentpilot.models.incident import Incident


def make_config() -> PilotConfig:
    return PilotConfig()


def test_triage_critical_incident() -> None:
    incident = Incident(title="Complete payment service outage", service="payments-service")
    result = triage_incident(incident, make_config())
    assert result.severity == "critical"


def test_triage_high_incident() -> None:
    incident = Incident(title="Payment service latency spike", service="payments-service")
    result = triage_incident(incident, make_config())
    assert result.severity == "high"


def test_triage_returns_actions() -> None:
    incident = Incident(title="Auth service degraded", service="auth-service")
    result = triage_incident(incident, make_config())
    assert len(result.recommended_actions) > 0


def test_triage_includes_service() -> None:
    incident = Incident(title="FX rate feed slow", service="fx-rate-service")
    result = triage_incident(incident, make_config())
    assert "fx-rate-service" in result.affected_services


def test_triage_no_api_key_uses_rules() -> None:
    config = make_config()
    incident = Incident(title="Database connection errors", service="payments-db")
    result = triage_incident(incident, config)
    assert result.severity in ("critical", "high", "medium", "low")


def test_a_configured_model_never_sets_severity(monkeypatch) -> None:
    import openai

    def refuse(*args, **kwargs):
        raise AssertionError("triage must not call a model")

    monkeypatch.setattr(openai, "OpenAI", refuse)
    result = triage_incident(
        Incident(title="Payments outage", service="payments"), PilotConfig(openrouter_api_key="k")
    )
    assert result.severity == "critical"


def test_keywords_match_whole_words() -> None:
    result = triage_incident(Incident(title="Download counter wrong", service="x"), PilotConfig())
    assert result.severity == "medium"


def test_caller_severity_wins() -> None:
    incident = Incident(title="Payments outage", service="x", severity="low")
    assert triage_incident(incident, PilotConfig()).severity == "low"


def test_installed_command_runs() -> None:
    from typer.testing import CliRunner

    from incidentpilot.cli import app

    result = CliRunner().invoke(app, ["--title", "Latency spike", "--service", "s", "--json"])
    assert result.exit_code == 0, result.output
    assert json.loads(result.output)["triage"]["severity"] == "high"


def test_draft_does_not_claim_a_resolution() -> None:
    response = run_incident_workflow(Incident(title="Latency spike", service="s"), PilotConfig())
    assert not any("restored" in t and "TODO" not in t for t in response.postmortem.timeline)
