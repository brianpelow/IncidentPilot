# IncidentPilot

> Rule-based incident triage, routing, runbook lookup and post-mortem drafting, run as a chain of small agents.

![CI](https://github.com/brianpelow/IncidentPilot/actions/workflows/ci.yml/badge.svg)
![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.12+-green.svg)

## Overview

IncidentPilot takes an incident title and service, and runs five steps in order: classify severity, pick the on-call route, find the runbook, draft a post-mortem skeleton, and record the result.

Built for SRE teams in regulated financial services and manufacturing.

## Agents

| Agent | What it does | Uses a model |
|---|---|---|
| Triage | Classifies severity from keywords, or takes `--severity` | No |
| Escalation | Maps service and severity to a team and an escalation path | No |
| Runbook | Finds a matching runbook in `RUNBOOK_DIR` and extracts its steps | No |
| Postmortem | Drafts a skeleton with TODO markers for facts it does not have | Optional, summary text only |
| Coordinator | Runs the steps in order as plain Python | No |

Severity decides who gets paged, so it never comes from a model. IncidentPilot does not page anyone or post to chat; it returns the route for another system to act on.

## Quick start

```bash
pip install git+https://github.com/brianpelow/IncidentPilot
incident-pilot --title "Payment latency spike" --service payments-service
incident-pilot --title "Payment latency spike" --service payments-service --json
```

## Configuration

| Variable | Description | Required |
|----------|-------------|----------|
| RUNBOOK_DIR | Folder of Markdown runbooks, default `runbooks` | No |
| OPENROUTER_API_KEY | Lets a model rewrite the post-mortem summary | No |
| PILOT_MODEL | OpenRouter model, default `openrouter/free` | No |
| PILOT_INDUSTRY | Industry context, default `fintech` | No |

## License

Apache 2.0