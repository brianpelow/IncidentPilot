# ADR 0001: Severity is decided by rules, never by a model

**Status:** Accepted
**Date:** 2026-12-30

## Context

Severity decides who is woken up. An answer that changes between two runs of the same alert cannot be reviewed afterwards, and a model outage must not stop triage.

## Decision

1. Severity comes from keyword rules, or from `--severity` when a person sets it.
2. Runbook steps come from the runbook, not from a model.
3. A model may write the post-mortem prose. Without one the tool still produces every result.

## Consequences

Rules miss wording nobody thought of. Raising severity by hand is the correction, and new wording becomes a new rule.
