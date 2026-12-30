# Security policy

## Reporting a vulnerability

Open a [private security advisory](https://github.com/brianpelow/IncidentPilot/security/advisories/new) rather than a public issue. Expect a first response within seven days.

## Scope

Reads alerts and local runbooks. It proposes who to page and does not page anyone. `OPENROUTER_API_KEY` is optional. When it is set, prompt text built from the inputs is sent to OpenRouter, a third party. Alert text can contain customer data.

## Supported versions

Fixes go to the `main` branch. There are no maintained release branches.
