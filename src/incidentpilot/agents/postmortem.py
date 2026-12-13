"""Postmortem agent - drafts structured post-mortem documents."""

from __future__ import annotations

from datetime import datetime

from incidentpilot.core.config import PilotConfig
from incidentpilot.models.incident import (
    EscalationResult,
    Incident,
    PostmortemResult,
    RunbookResult,
    TriageResult,
)


def draft_postmortem(
    incident: Incident,
    triage: TriageResult,
    escalation: EscalationResult,
    runbook: RunbookResult,
    config: PilotConfig,
) -> PostmortemResult:
    """Draft a structured post-mortem for the incident."""
    if config.has_api_key:
        return _ai_postmortem(incident, triage, escalation, runbook, config)
    return _template_postmortem(incident, triage, escalation, runbook, config)


def _ai_postmortem(
    incident: Incident,
    triage: TriageResult,
    escalation: EscalationResult,
    runbook: RunbookResult,
    config: PilotConfig,
) -> PostmortemResult:
    try:
        import json

        from openai import OpenAI

        client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=config.openrouter_api_key)

        prompt = f"""You are an SRE writing a blameless post-mortem for a {config.industry} engineering team.

Incident: {incident.title}
Service: {incident.service}
Severity: {triage.severity}
Affected services: {", ".join(triage.affected_services)}
Impact: {triage.impact_summary}
On-call team: {escalation.oncall_team}
Runbook used: {runbook.runbook_name}
Estimated resolution: {runbook.estimated_resolution_minutes} minutes

Write a blameless post-mortem as JSON with:
- title: string
- summary: 2-3 sentence executive summary
- timeline: list of 5-7 timeline entries (format: "HH:MM - event description")
- root_cause: 1-2 sentence root cause statement
- contributing_factors: list of 3-5 contributing factors
- action_items: list of 5-7 specific, assignable action items
- compliance_notes: compliance implications for {config.industry} (SOX, PCI-DSS, FFIEC as relevant)

Return only valid JSON."""

        message = client.chat.completions.create(
            model=config.model,
            max_tokens=800,
            messages=[{"role": "user", "content": prompt}],
        )
        data = json.loads(message.choices[0].message.content)
        return PostmortemResult(**data)
    except Exception:
        return _template_postmortem(incident, triage, escalation, runbook, config)


def _template_postmortem(
    incident: Incident,
    triage: TriageResult,
    escalation: EscalationResult,
    runbook: RunbookResult,
    config: PilotConfig,
) -> PostmortemResult:
    now = datetime.utcnow().strftime("%H:%M")
    return PostmortemResult(
        title=f"Post-Mortem: {incident.title}",
        summary=(
            f"A {triage.severity} severity incident affected {incident.service} "
            f"and was handled by {escalation.oncall_team}. "
            f"Estimated resolution time: {runbook.estimated_resolution_minutes} minutes."
        ),
        timeline=[
            f"{now} - Incident triggered: {incident.title}",
            f"{now} - Triage completed, severity classified as {triage.severity}",
            (
                f"{now} - {escalation.oncall_team} paged via "
                f"{', '.join(escalation.notification_channels[:2])}"
            ),
            f"{now} - Runbook {runbook.runbook_name} retrieved and executed",
            f"{now} - Service restored, monitoring confirmed stable",
            f"{now} - Post-mortem drafted",
        ],
        root_cause=f"Root cause under investigation for {incident.service}. See action items.",
        contributing_factors=[
            "Insufficient alerting threshold calibration",
            "Missing automated runbook execution",
            "Gap in end-to-end monitoring coverage",
        ],
        action_items=[
            f"Review and tune alerting thresholds for {incident.service}",
            "Add automated health check for affected code path",
            f"Update runbook {runbook.runbook_name} with lessons learned",
            "Schedule chaos engineering exercise to validate detection",
            f"Review on-call rotation for {escalation.oncall_team}",
            "Implement automated rollback trigger for this failure mode",
        ],
        compliance_notes=(
            "This incident must be logged in the change management system within 1 hour per "
            + (
                "FFIEC and SOX requirements"
                if config.industry == "fintech"
                else "IEC 62443 requirements"
            )
            + ". Post-mortem review required within 5 business days."
        ),
    )
