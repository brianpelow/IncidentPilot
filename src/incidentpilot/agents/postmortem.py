"""Postmortem agent - drafts structured post-mortem documents."""

from __future__ import annotations

from datetime import UTC, datetime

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
    """Draft a post-mortem skeleton. A model may rewrite the summary and nothing else."""
    draft = _template_postmortem(incident, triage, escalation, runbook, config)
    if config.has_api_key:
        draft.summary = _ai_summary(incident, triage, draft.summary, config)
    return draft


def _ai_summary(
    incident: Incident, triage: TriageResult, fallback: str, config: PilotConfig
) -> str:
    prompt = (
        f"Rewrite this incident summary in 2-3 plain sentences for {config.industry} executives. "
        "Use only these facts. Do not state a cause, a duration or a resolution.\n"
        f"Title: {incident.title}\nService: {incident.service}\n"
        f"Severity: {triage.severity}\nDraft: {fallback}"
    )
    try:
        from openai import OpenAI

        client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=config.openrouter_api_key)
        message = client.chat.completions.create(
            model=config.model,
            max_tokens=300,
            messages=[{"role": "user", "content": prompt}],
        )
        return message.choices[0].message.content or fallback
    except Exception:  # noqa: BLE001 - prose is optional; any model failure keeps the draft
        return fallback


def _template_postmortem(
    incident: Incident,
    triage: TriageResult,
    escalation: EscalationResult,
    runbook: RunbookResult,
    config: PilotConfig,
) -> PostmortemResult:
    now = datetime.now(UTC).strftime("%H:%M")
    return PostmortemResult(
        title=f"Post-Mortem: {incident.title}",
        summary=(
            f"A {triage.severity} severity incident affected {incident.service} "
            f"and was routed to {escalation.oncall_team}. Resolution details are to be completed."
        ),
        timeline=[
            f"{now} UTC - Incident recorded: {incident.title}",
            f"{now} UTC - Severity classified as {triage.severity}",
            f"{now} UTC - Routed to {escalation.oncall_team}",
            "TODO - Mitigation started",
            "TODO - Service restored",
        ],
        root_cause=f"Root cause under investigation for {incident.service}. See action items.",
        contributing_factors=["TODO - Complete during the review"],
        action_items=[
            f"Review and tune alerting thresholds for {incident.service}",
            "Add automated health check for affected code path",
            f"Update runbook {runbook.runbook_name} with lessons learned",
            "Schedule chaos engineering exercise to validate detection",
            f"Review on-call rotation for {escalation.oncall_team}",
            "Implement automated rollback trigger for this failure mode",
        ],
        compliance_notes=(
            "If this is a computer-security incident at a US bank, check the 36-hour "
            "notification rule (12 CFR 53, 225 and 304)."
            if config.industry == "fintech"
            else "Check the incident reporting duties that apply to this site."
        ),
    )
