# Changelog

## 0.2.0 (2026-12-11), preview

Scope format: adds an optional `## 8 Exceptions` section. Scopes written by 0.1.0 stay valid, and the baseline is unchanged (hash `92b5bcf0`).

- **define-scope: guided and auto modes.** Pick one with the argument `guided` (default) or `auto`; auto is also used when you say you can't answer questions.
  - Guided: a brain dump of the rules you know, then section by section: a short intro and question, the proposed entries, a menu (accept all, edit each entry, skip, or add any number of rules), and a review before the section is saved.
  - Your rules are never cut silently; a missing reason is proposed and marked as Claude's; conflicts with inherited rules need your approval (inherited HARD rules can't be weakened).
  - Work in progress is saved to `.agent-scopes/local/<name>.scope-draft.md`: edit it any time, or resume from it later.
  - A status line ends every reply with the mode, step, section and line counts.
  - Update starts with "What needs updating?": rules, exceptions, re-sync with the parent, or lessons from traces.
- **Exceptions.** `- EXC-n TARGET: what applies instead. — reason | until: <event or date>`.
  - One rule or fact per exception; `until:` is required; at most 10. HARD rules never get exceptions: a rule that needs one moves out of HARD.
  - define-scope proposes them for repo defects (a broken build wrapper, an ADR table with no migration) instead of workaround rules, and the generated settings allow the exact command that checks `until:`.
  - work-in-scope applies an exception only while `until:` is unmet, reports it as void once met, cites it in the trace, and never adds one.
  - The checker validates targets, `until:` and the budget.
- **define-scope discovery.** Checks for defects; takes the version the build and CI agree on and lists the contradiction; suggests HARD rules for applied migrations and published APIs.
- **Format spec.** An example of rule numbering across three levels.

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
