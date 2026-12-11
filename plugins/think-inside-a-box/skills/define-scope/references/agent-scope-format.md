# Agent scope format

Spec for `<name>-agent-scope.md`. define-scope writes it; work-in-scope reads it. `scripts/check_agent_scope.py` enforces it.

## Locations

| File | Path | Git |
|---|---|---|
| Team scope | `.agent-scopes/<name>-agent-scope.md` | committed |
| Personal scope | `.agent-scopes/local/<name>-agent-scope.md` | ignored |
| Baseline (shipped, editable) | `.agent-scopes/baseline-agent-scope.md` | committed |
| Claude Code enforcement | `<scope path minus .md>.claude-settings.json` | as its scope |
| Traces (work-in-scope) | `agent-logs/<yyyy-mm-dd>-<name>-<task-slug>.trace.md` | ignored |
| Handoffs (unfinished work) | `agent-logs/<yyyy-mm-dd>-<name>-<task-slug>.handoff.md` | ignored |

`<name>` is lowercase-kebab and unique across `.agent-scopes/` and `.agent-scopes/local/`. A personal scope may extend a team scope, never reuse its name.

## Skeleton

Sections in this order; HARD first so it is read before anything else.

```markdown
---
name: orders-service
extends: baseline@1942b6c0     # parent@hash, or none (baseline only)
owner: orders-team
updated: 2026-12-09
targets: [claude-code]
---
# orders-service agent scope
legend: HARD = never cross; stop and escalate · untagged = default; deviate only with a stated reason · (prefer) = style · scope/ID = inherited

## HARD constraints
## 1 Context
## 2 Practices
## 3 Thinking
## 4 Boundaries
## 5 Harness
## 6 Escalation
## 7 Traces
## 8 Exceptions        # optional
```

The legend line is copied verbatim into every scope so any agent or human can read the scope without this spec.
`hash` = `python -I scripts/check_agent_scope.py --hash <parent-file>`; `unverified` when Python was unavailable (re-sync later).

## Line types

Only these. No prose.

| Type | Form | Example |
|---|---|---|
| Rule | `- ID Imperative sentence. — reason` | `- PRC-1 Constructor injection only; no field @Autowired. — testable without Spring context` |
| Thinking rule | rule + `\| trace: <Traces field>` | `- THK-3 Reproduce before fixing. — no fix without evidence \| trace: Reproduction` |
| Fact | `key: value` | `stack: Java 21 · Spring Boot 3.3.x · Maven wrapper` |
| Sub-label | `shared:` `solve:` `review:` (Thinking only) | |
| Override | `- parent/ID override: new rule or removed. — reason` | `- baseline/PRC-3 override: removed. — cleanup sprint` |
| Exception | `- EXC-n TARGET: what applies instead. — reason \| until: <event or date>` | `- EXC-1 PRC-2: No outbox table yet; escalate before publishing events. — ADR 0004 not built \| until: a migration creates outbox` |

- IDs: `H` `CTX` `PRC` `THK` `BND` `HRN` `ESC` `EXC` + `-n`, numbered per scope, each code only in its own section.
- IDs are permanent: rewording keeps the ID; a new rule takes the next free number; a removed ID is never reused. Overrides and inheritance checks find rules by ID.
- Inherited IDs carry the defining scope's prefix, kept through all levels: `baseline/H-2`, never `team/baseline/H-2`.
- Own IDs start at 1 in each section, whatever the parent holds. A personal scope extending `orders-service` (which extends `baseline`):
  ```
  - baseline/H-1 …         from baseline
  - orders-service/H-1 …   from orders-service
  - H-1 …                  this scope's own
  ```
- The reason is required: it lets an agent handle unforeseen cases and a reviewer judge exceptions.
- A thinking rule must name a trace; one nobody can observe being followed is cut.

## Writing

Each line costs attention on every task. Apply these to every line:

- **Cut test**: remove a word, a clause or the whole line; if the agent would act the same, leave it removed.
- **Omit** what a competent agent does unprompted, what tooling already enforces (compiler, formatter, linter, CI), and what the parent already says.
- **Imperative and absolute**: `Use X`, `Never Y`. No hedges or politeness (please, try to, make sure, where possible, it is important, should, always ensure, in order to).
- **Concrete**: name the path, class, command or domain (`src/main/avro/`, `./mvnw verify`) instead of describing it.
- **One behavior per rule**: split a rule that joins unrelated actions with "and".
- **Reason = consequence in 2–6 words** (`checksum mismatch fails deploys`), not a restatement of the rule.
- **Facts are lists**: `·`-separated values, no sentences.

| Before | After |
|---|---|
| `- PRC-4 Please make sure you always use constructor injection where possible. — it is important for testability` | `- PRC-4 Constructor injection only. — testable without Spring context` |
| `- PRC-5 Code must compile and pass formatting. — quality` | *(cut: CI and spotless enforce it)* |
| `stack: The service is written in Java 21 using Spring Boot 3.3` | `stack: Java 21 · Spring Boot 3.3.x` |

## Severity

| Level | Marked by | Agent | Review |
|---|---|---|---|
| HARD | lives in `## HARD constraints` | never cross; escalate | blocker |
| DEFAULT | no tag | follow, or deviate with a reason recorded in the trace | blocker if no reason given |
| PREFER | `(prefer)` after the ID | style | nit |

HARD rules may concern any layer but are written only in the HARD section. HARD rules have no exceptions: a rule that needs one is DEFAULT and moves out of HARD.

## Sections

- **HARD constraints**: inherited first, then own. ≤ 10. Reserve for irreversible, externally visible, security or compliance.
- **1 Context**: facts `covers` `non-goals` `stack` `deps` `architecture` `glossary`; `CTX` rules for known pitfalls.
- **2 Practices**: fact `verify` (exact build/test/lint commands); `PRC` rules for conventions, testing, errors, logging.
- **3 Thinking**: fact `priorities` (one ranked line); `THK` rules under `shared:` `solve:` `review:`.
- **4 Boundaries**: facts `official` (official docs of the stack, cite directly; list domains), `repo` (this repo; truth for conventions), `community` (ideas only, confirm in official; list domains), `blocked`; `BND` rules for actions, environments, data, off-limits paths.
- **5 Harness**: facts `autonomy` `plan-first` `tools` `budget` `handoff` (path and fields for unfinished work) `enforced-by` (settings file and the rule IDs it backs); `HRN` rules. A trace records what was done; a handoff holds what the next agent needs to resume, and exists only while work is unfinished.
- **6 Escalation**: `ESC` rules, each a situation where the agent stops and asks. Going out of scope openly is allowed; silently is not.
- **7 Traces**: fact `file`; one `- Field: what to record` line per trace field. Every THK trace must be listed. Traces cite rules as `ID: full rule text`, so a trace stays readable after the scope changes.
- **8 Exceptions** (optional): approved, temporary carve-outs from one rule or fact each. `TARGET` is a rule ID or fact key in this scope, never a HARD rule. Say what applies instead, why, and `until:` an event an agent can check or a date. When `until:` is met, the exception is void and the target applies again; the agent reports it as `baseline/ESC-3`. Exceptions never loosen generated settings. Only a human adds them, through define-scope.

## Inheritance

A child is written flattened (parent content + its own), so every scope is self-contained and usable by tools that don't know `extends`.

1. **HARD**: parent HARD rules copied verbatim, first, under prefixed IDs. A child cannot remove, weaken or reword them; only the parent can change. Child `H-n` follow.
2. **Other rules**: copied under prefixed IDs. The child may tighten freely; relaxing or removing needs an `override:` line with a reason. HARD rules cannot be overridden.
3. **Facts**: the child's value replaces the parent's; unset keys are copied. Tier domains merge by union; parent-blocked stays blocked.
4. **Traces**: union.
5. **Exceptions**: copied under prefixed IDs; an unprefixed target names a rule of the defining scope (`orders-service/EXC-1 PRC-2:` → `orders-service/PRC-2`). A child removes one with an override line.
6. **Staleness**: `extends: parent@hash`; a hash mismatch means re-sync.

## Budgets

| Part | Limit |
|---|---|
| Whole scope | ~120 non-empty lines; 160 ceiling |
| HARD | ≤ 10 rules |
| Own rules per other section | ≤ 7 |
| Own exceptions | ≤ 10; a lasting one becomes a rule change |
| Any line | one sentence; link a doc for detail |

Over budget: link docs, move shared rules up to a parent, or split the scope.
