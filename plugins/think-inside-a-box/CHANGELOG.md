# Changelog

## 0.1.0 (2026-12-10), preview

First public release.

- **define-scope:** interviews the engineer, inspects the repo and writes `<name>-agent-scope.md` plus generated Claude Code permissions. It can also update, re-sync and learn from traces.
  - Offers, and adds only on approval, one line that makes every session use the scope:
    - team scopes: `CLAUDE.md` (and `AGENTS.md` if present);
    - personal scopes: `CLAUDE.local.md`.
- **work-in-scope:** solves issues and reviews PRs within a scope, and writes a trace that cites rules by their full text.
  - In a review, it judges the PR by the base branch's scope.
  - It checks the parent hash and applies any parent HARD rule a stale scope is missing.
  - It writes handoffs and resumes from them, and briefs subagents with the scope.
- **Baseline scope:**
  - hard limits on secrets, destructive commands, production, scope edits, unvetted outside code, dependencies, and untested claims;
  - handoff rules `HRN-1` (write one before stopping unfinished work) and `HRN-2` (resume from one).
- **Format checker** `check_agent_scope.py`: standard library only, run with `python -I`.
