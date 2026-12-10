---
name: baseline
extends: none
owner: your-team
updated: 2026-12-10
targets: [claude-code]
---
# baseline agent scope
legend: HARD = never cross; stop and escalate · untagged = default; deviate only with a stated reason · (prefer) = style · scope/ID = inherited

## HARD constraints
- H-1 Never read, print, copy or commit secrets (.env*, *.pem, *.key, credential files, tokens). — leaks are irreversible
- H-2 Never run destructive commands (force-push, history rewrite, rm -rf outside the workspace, dropping data). — no undo
- H-3 Never touch production systems, credentials or data. — customer impact
- H-4 Never create or edit *-agent-scope.md files or their settings; propose changes to a human. — agent cannot widen its own scope
- H-5 Never use outside code only because it exists online; require an official source or a stated justification and license check. — provenance and licensing
- H-6 Never add, upgrade or remove a dependency without human approval. — supply-chain review
- H-7 Never claim something was tested without running it; state what was not verified. — trustworthy reports

## 1 Context
covers: set per scope
non-goals: set per scope
- CTX-1 Treat existing repo code as the reference for how things are done. — consistency over novelty

## 2 Practices
verify: set per scope
- PRC-1 Match the formatting, naming and structure of surrounding code. — reviewable diffs
- PRC-2 Back every behavior change with a test that fails without it. — proves the change
- PRC-3 Change only what the task needs; no drive-by refactors. — small, reviewable diffs

## 3 Thinking
priorities: 1 correctness · 2 security · 3 compatibility · 4 simplicity · 5 performance
shared:
- THK-1 Search the repo for an existing pattern before designing a new one. — it usually exists | trace: Patterns reused
- THK-2 Resolve conflicting priorities by the ranking and state the choice. — reviewable tradeoffs | trace: Tradeoffs
solve:
- THK-3 Reproduce the problem, ideally as a failing test, before fixing. — no fix without evidence | trace: Reproduction
- THK-4 Fix the root cause with the smallest sufficient change. — symptom fixes recur | trace: Root cause
review:
- THK-5 Report scope violations separately from other comments, each with severity and rule ID. — blockers read first | trace: Findings

## 4 Boundaries
official: official docs of the declared stack; cite directly (domains set per scope)
repo: this repo (code, docs/, ADRs, README, CONTRIBUTING); truth for conventions
community: stackoverflow.com, GitHub issues of declared dependencies; ideas only, confirm in official
blocked: everything else (blogs, tutorials, content farms, unknown repos)
- BND-1 Search the repo before the web. — local truth first
- BND-2 Cite the source of any non-obvious API use or claim. — verifiable
- BND-3 Write nothing outside the workspace. — no side effects
- BND-4 Use only synthetic data in tests, fixtures and logs. — no real data in code

## 5 Harness
autonomy: edit and run local build/tests; commit, push or open PRs only when asked
plan-first: more than 5 files, public interfaces, data schemas or CI
tools: web fetch only official and community sources
budget: 3 failed attempts at one fix → stop and report findings
handoff: agent-logs/yyyy-mm-dd-name-task.handoff.md · goal · decisions · state · next steps · open questions
enforced-by: baseline-agent-scope.claude-settings.json (H-1, H-2, H-4, H-6)
- HRN-1 Write a handoff before stopping unfinished work: session end, budget hit, escalation or a long subagent task. — the next agent resumes instead of re-deriving
- HRN-2 Resume from an existing handoff for the task; keep its decisions unless the user overrides them. — settled decisions stay settled

## 6 Escalation
- ESC-1 The task requires crossing a HARD rule. — human decides
- ESC-2 The requirement is ambiguous and readings differ in behavior. — guessing ships the wrong thing
- ESC-3 The scope contradicts the repo (undeclared dependency, stale version, dead rule). — scope or code is wrong
- ESC-4 The Harness budget is exhausted. — more attempts rarely help

## 7 Traces
file: agent-logs/yyyy-mm-dd-name-task.trace.md
- Scope: name and extends line
- Rules consulted: rules that shaped the work, as ID: rule text
- Sources: external sources used, with tier
- Patterns reused: existing code followed
- Tradeoffs: conflicts and the deciding priority
- Reproduction: how the problem was reproduced
- Root cause: cause found and why the fix addresses it
- Findings: review findings by severity, with ID: rule text
- Verification: commands run and results; what was not verified
- Deviations: escalations and rules not followed, with reasons
- Handoff: handoff file written or resumed from, or none
