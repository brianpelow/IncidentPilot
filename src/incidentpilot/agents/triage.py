"""Triage agent - classifies incident severity and affected services."""

from __future__ import annotations

import re

from incidentpilot.core.config import PilotConfig
from incidentpilot.models.incident import Incident, TriageResult

SEVERITY_KEYWORDS = {
    "critical": [
        "down",
        "outage",
        "unavailable",
        "breach",
        "data loss",
        "payment failure",
        "complete failure",
    ],
    "high": ["degraded", "slow", "latency", "spike", "elevated", "partial", "intermittent"],
    "medium": ["warning", "increased", "unusual", "anomaly", "approaching"],
    "low": ["informational", "minor", "cosmetic", "non-urgent"],
}


def triage_incident(incident: Incident, config: PilotConfig) -> TriageResult:
    """Classify an incident from fixed rules.

    Severity decides who gets paged, so it never comes from a model. A severity
    set by the caller wins over the rules.
    """
    text = f"{incident.title} {incident.description}".lower()
    severity = "medium"
    confidence = "low"
    if incident.severity in SEVERITY_KEYWORDS:
        severity, confidence = incident.severity, "high"
    else:
        for level, keywords in SEVERITY_KEYWORDS.items():
            if any(re.search(rf"\b{re.escape(kw)}\b", text) for kw in keywords):
                severity, confidence = level, "medium"
                break

    affected = [incident.service] if incident.service else ["unknown"]

    actions = {
        "critical": [
            "Page primary and secondary on-call immediately",
            "Open war room bridge",
            "Notify engineering leadership",
            "Check for recent deployments in last 2 hours",
            "Initiate rollback procedure if deployment-related",
        ],
        "high": [
            "Page primary on-call",
            "Check monitoring dashboards for anomalies",
            "Review recent deployments",
            "Begin investigation in #incidents channel",
        ],
        "medium": [
            "Notify on-call via Slack",
            "Monitor for escalation",
            "Log in incident tracker",
        ],
        "low": [
            "Create ticket for investigation",
            "Monitor during business hours",
        ],
    }.get(severity, ["Investigate and monitor"])

    return TriageResult(
        severity=severity,
        affected_services=affected,
        impact_summary=f"{severity.title()} severity incident affecting {', '.join(affected)}.",
        recommended_actions=actions,
        confidence=confidence,
    )
