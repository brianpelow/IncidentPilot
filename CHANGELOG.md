# Changelog

## [Unreleased]

## 2026-12-30

### Fixed
- The installed `incidentpilot` command crashed on start.
- `--severity` was ignored.
- The post-mortem said service was restored when nothing had checked.
- `typer` was used but not declared as a dependency.

### Changed
- Default model is `openrouter/free`; the named free model was withdrawn.
- Removed the claim that the agents run on LangGraph. They never did.

### Added
- First architecture decision record: severity is decided by rules, never by a model.
- Security policy.

### Security
- GitHub Actions are pinned to commit hashes, and workflows run with read-only tokens unless a job needs more.
- The dependency lock file is committed, checked in CI and refreshed.

## [0.1.0] - 2026-04-12

### Added
- LangGraph multi-agent incident response workflow
- TriageAgent, EscalationAgent, RunbookAgent, PostmortemAgent
- CoordinatorAgent orchestrating full response workflow
- CLI entry point
- Nightly agent workflow