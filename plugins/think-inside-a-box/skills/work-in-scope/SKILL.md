---
name: work-in-scope
description: Works within an "agent scope", a NAME-agent-scope.md file in .agent-scopes/ that sets an agent's limits for a repo (tech stack, practices, priorities, hard constraints, allowed sources, environment limits, escalation rules) while solving an issue or reviewing a pull request. Loads and integrity-checks the scope, keeps every step within it, escalates instead of silently leaving it, and writes an auditable trace to agent-logs/. Use this whenever the user names a scope ("use the orders scope", "in scope mode", "think inside the box"), whenever CLAUDE.md or AGENTS.md points to a scope, and whenever a repo containing .agent-scopes/ is asked to fix a bug, implement an issue, resume unfinished work, or review a PR, diff or branch, even if the user doesn't mention the scope. Scopes are created with the define-scope skill.
---

# work-in-scope

Do the task within scope: follow its rules, go out of scope only openly, and record evidence of both.

## 1. Load the scope

A scope is complete on its own (parent rules are copied in) and explains its markers in its `legend:` line.

1. **Resolve**: the name given (`<name>` or `<name> scope`) in `.agent-scopes/` or `.agent-scopes/local/`. With no name: if there's one scope other than baseline, use it; if there are several, ask. With no `.agent-scopes/`: say so and suggest define-scope.
2. **Integrity** (team scopes): `git status --porcelain .agent-scopes/`. Uncommitted or untracked changes to the scope → show them and continue only on the user's confirmation. They may be an agent widening its own scope.
3. **Review mode: use the base branch's scope** (`git show <base>:.agent-scopes/<name>-agent-scope.md`). A PR must not be judged by rules it changes itself.
4. **Parent check**: compare the `extends` hash with `tr -d '\r' < .agent-scopes/<parent>-agent-scope.md | sha256sum | cut -c1-8`. On a mismatch, tell the user the scope is stale (re-sync with define-scope) and also apply any parent HARD rule missing from the scope. Skip for `none` and `@unverified`.
5. **Read the whole scope.** HARD rules apply to every step. Never edit a scope or its settings (`baseline/H-4`); if the scope is wrong, report it.
6. **Handoff**: if `agent-logs/` has a `.handoff.md` for this task, read it and resume from its next steps. Keep its decisions unless the user overrides them.

## 2. Work within it

- **Mode**: *solve* for an issue, bug or feature; *review* for a PR, diff or branch. Apply `shared:` plus the mode's Thinking rules.
- **Priorities**: resolve conflicts by the scope's ranking and record the choice.
- **Sources**: search `repo` first; cite `official` directly; confirm `community` in `official` before use; never use `blocked`.
- **Harness**: stay within `autonomy`; when a `plan-first` trigger applies, write the plan and get approval before editing; stop when `budget` is spent.
- **Deviations**: a DEFAULT rule may be broken only with a reason, recorded in the trace. `(prefer)` rules are style.
- **Exceptions** (section 8, if present): an `EXC` line replaces its target rule or fact while its `until:` is unmet. Check `until:` before relying on it; once met (the event is visible in the repo, or the date has passed), the exception is void: follow the target and report it as `ESC-3`. Never add an exception; when a rule doesn't fit, escalate and record "proposed exception: …" under Deviations.
- **Out of scope**: when a HARD rule would have to be crossed or an ESC rule applies, stop. State the rule, why the scope doesn't fit, and the options. Never cross silently.
- **Subagents** don't load this skill. Give each one the scope path, its HARD rules, the mode and the rules for its subtask, and require a handoff if it stops unfinished.

### Solve

1. Restate the issue and the rules that bear on it.
2. Investigate per the `solve:` rules (reproduce, find the root cause, reuse existing patterns).
3. Plan, if a `plan-first` trigger applies.
4. Implement following Practices.
5. Run the `verify` commands. Report results exactly; name anything not run.

### Review

1. Get the diff (`gh pr diff <n>`, or `git diff <base>...<head>`) and read the surrounding code of each change.
2. If the diff touches `.agent-scopes/` or `*-agent-scope.claude-settings.json`, report it as a blocker needing the scope owner's approval, whatever the change. These files set the rules for every later review.
3. Check every change against the scope, starting with HARD and the `review:` focus areas.
4. **Drift**: if the diff contradicts the scope (a dependency not in `deps`, a version not in `stack`, a pattern a rule forbids that is now widespread), flag it as `ESC-3` drift for a human to decide whether the scope or the code is wrong. A diff that meets an exception's `until:` (adds the missing table, fixes the build) → note that the exception can be removed.
5. Report in chat:

```markdown
**Verdict**: request changes | approve with nits | approve
| Severity | Rule | Where | Issue | Fix |
|---|---|---|---|---|
| blocker | H-2 | OrderController.java:48 | removes `status` from response | keep field; add `state` alongside |
**Drift**: …
**Other findings** (not scope rules): …
```

Severity: a HARD violation, or a DEFAULT violation with no stated reason → blocker; a DEFAULT violation with a reason → comment; `(prefer)` → nit.
Post to the PR only if asked.

## 3. Write the trace

Write `agent-logs/<yyyy-mm-dd>-<name>-<task-slug>.trace.md` (create the folder if needed; it is gitignored). Use the fields from the scope's Traces section, in order; write `n/a` for fields that don't apply to this mode. One line per entry; no prose. Cite rules and applied exceptions as `ID: full rule text`: the scope may change later, the trace must still read correctly.

```markdown
# trace: fix duplicate order events (#412)
scope: orders-service · extends: baseline@92b5bcf0 · mode: solve · 2026-12-09
## Rules consulted
- CTX-3: Kafka is at-least-once: consumers must be idempotent, deduplicating on eventId.
- PRC-5: Test persistence and Kafka with Testcontainers, never H2 or embedded brokers.
## Verification
- ./mvnw -q spotless:check verify → pass (41 tests)
## Deviations
- none
```

## 4. Hand off unfinished work

If the work stops unfinished (budget spent, escalation pending, session ending), write the scope's `handoff:` file (default `agent-logs/<yyyy-mm-dd>-<name>-<task-slug>.handoff.md`): goal, decisions with reasons, state (files changed, what was verified), next steps, open questions. One line per entry. When the task completes, delete the handoff; the trace keeps the record.

End with a short summary to the user: outcome, any deviations, and the trace and handoff paths.
