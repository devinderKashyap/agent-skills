---
name: define-scope
description: Guides an engineer through defining an "agent scope", a concise NAME-agent-scope.md file that defines how an AI coding agent works in a repo. It covers tech stack, coding practices, how to think and prioritize, hard constraints, allowed and blocked knowledge sources, environment and action limits, harness autonomy, escalation triggers and required traces, plus generated Claude Code permission settings that enforce what can be enforced. Scopes can inherit from a parent scope (a baseline ships with the skill). Use this whenever someone wants to set guardrails, rules, scope, a rulebook, an onboarding checklist or a "mode" for an agent in a codebase, restrict which websites or sources an agent may use, write down team conventions for AI agents, or create, update, extend or re-sync a scope, even if they never say "scope". The scopes it writes are consumed by the work-in-scope skill.
---

# define-scope

Turn what an engineer knows implicitly about a repo into a short scope file an agent will follow.

A scope works only if it is **short** (it's read in full before every task, and long scopes get skimmed) and puts **HARD rules first** (so no model misses them). Every step below serves those two goals.

**Only a human starts this skill.** If an agent's own reasoning invoked it mid-task (for example, work-in-scope hit a limit), write nothing. Report the needed change instead; an agent must not widen its own scope.

## Files

- `references/agent-scope-format.md`: format, severity, inheritance, budgets. Read in full before drafting.
- `examples/orders-service-agent-scope.md` and its `.claude-settings.json`: a finished child scope (Java 21 / Spring Boot). Match its density.
- `references/discovery.md`: what to read in the repo (step 3).
- `references/enforcement.md`: settings generation (step 7).
- `assets/baseline-agent-scope.md` and its `.claude-settings.json`: the shipped parent.
- `scripts/check_agent_scope.py`: validator and hash tool.

## Workflow

### 1. Set up (first time in a repo)

If `.agent-scopes/` is missing: create `.agent-scopes/` and `.agent-scopes/local/`, offer to copy the baseline scope and its settings from `assets/` into `.agent-scopes/` (the team's to edit; default parent of every scope), and add `.agent-scopes/local/` and `agent-logs/` to `.gitignore`.

### 2. Identity

Propose defaults and confirm:
- **Mode**: new, update, re-sync (parent changed or `extends` is `@unverified`; the validator reports `STALE`), or learn from traces (only when the user picks it or asks for it).
- **Name**: lowercase-kebab, not already used in `.agent-scopes/` or `.agent-scopes/local/`.
- **Team or personal**: `.agent-scopes/` or `.agent-scopes/local/`.
- **Parent**: `baseline` unless another scope fits better.
- **Targets** (AI tools to support): `[claude-code]` unless stated.

### 3. Discover

Read the repo per `references/discovery.md` (read-only). Show the detected Context and Practices as a draft to confirm, not as questions. Report contradictions instead of picking a side.

### 4. Interview for the implicit

Ask only what the repo can't tell you, a few questions at a time, each with a suggested answer:

| Section | Ask |
|---|---|
| HARD | What would be a disaster even once? |
| Context | What has bitten the team? What should an agent leave alone even if it looks wrong? |
| Practices | Conventions not visible in config; what "done" means beyond green tests |
| Thinking | Priority ranking when goals conflict; how they debug; what they check first in a PR |
| Boundaries | Trusted sources beyond official docs; off-limits environments and data |
| Harness | What the agent may do without asking; when to plan first; when to give up; where handoffs go |
| Escalation | When would you rather be asked than told? |

Skip what the parent covers, and say so ("baseline covers secrets and force-push; anything to add?").

### 5. Compress

Rewrite every answer as `- ID Rule. — reason` following agent-scope-format.md "Writing", and show it back so the engineer can confirm nothing was lost. Do this yourself; the engineer should never have to ask for shorter text.
- **HARD candidate**: ask whether it has legitimate exceptions. If yes, it is DEFAULT.
- **Thinking rule**: ask what would show it was followed. That becomes its trace; with no answer, drop the rule.
- **No reason given**: ask whether the rule is still needed.
- **Description vs instruction**: what the stack *is* goes in facts; what to *do* goes in rules.
- **Over budget**: link docs, move shared rules to a parent, or split. Don't let it grow.

### 6. Merge and validate

Flatten with the parent per agent-scope-format.md "Inheritance". If the engineer wants to loosen an inherited HARD rule, explain that only the parent can change it, and offer to note it as a proposed parent change. Set `extends: <parent>@<hash>`, then run until it passes:

```bash
<py> -I scripts/check_agent_scope.py --hash .agent-scopes/<parent>-agent-scope.md
<py> -I scripts/check_agent_scope.py .agent-scopes/<name>-agent-scope.md --parent .agent-scopes/<parent>-agent-scope.md
```

`<py>` is the first of `python3`, `python`, `py -3` whose `--version` prints `Python 3`. If none does, tell the user once: "Python 3 not found: format check skipped. Install Python 3 and re-run define-scope to validate." Then set `extends: <parent>@unverified` and continue.

Then do a final cut pass over the scope's own lines (inherited lines are verbatim): apply the cut test from "Writing" to every line, and resolve each `WARN` the validator printed.

### 7. Enforce

Per `references/enforcement.md`, write the settings file next to the scope (parent's entries plus the scope's own), fill in `enforced-by:`, and tell the user which rules are enforced and which are instructions only.

### 8. Review and hand off

Show the full scope and settings. Write files only after confirmation. Then:
- Offer to merge the settings into `.claude/settings.json` (team) or `.claude/settings.local.json` (personal). Do it only on an explicit yes.
- Offer to add this pointer, so every session picks up the scope without being told: team scope → `CLAUDE.md` (and `AGENTS.md` if present); personal scope → `CLAUDE.local.md`. Add it only on an explicit yes:
  `- Work within .agent-scopes/<name>-agent-scope.md: use the work-in-scope skill by default and apply the scope to every action.`
- Team scope: remind them to commit it; work-in-scope distrusts a team scope with uncommitted changes.
- Usage: `/think-inside-a-box:work-in-scope <name>` (or "use the <name> scope") to solve an issue or review a PR.

## Update and re-sync

- **Update**: apply the change through steps 5–8 and bump `updated:`.
  - Keep IDs permanent (agent-scope-format.md "Line types"): reword in place; new rules take the next free number; never reuse a removed ID.
  - Before writing, show the change summary, HARD changes first: put the current scope (`git show HEAD:.agent-scopes/<name>-agent-scope.md`, or a copy if uncommitted) and the draft in two temp folders under the same file name, then run `<py> -I scripts/check_agent_scope.py <draft> --previous <current>`. Without Python, list the changes yourself.
  - Regenerate the settings file and `enforced-by:` whenever a rule they back is changed, added or removed, so nothing stale stays enforced and nothing new goes unenforced.
  - Updating a parent: scopes that extend it report `STALE` on their next validation; tell the user.
- **Re-sync**: rebuild inherited parts from the new parent, keep the child's own rules and overrides, show changed inherited HARD rules first, update the hash, validate.
- **Learn from traces**: first ask permission, naming the `agent-logs/` files you will read; traces can hold command output. Look for repeated deviations with the same reason, escalations and drift flags. Propose each as a compressed rule change with the trace lines behind it, and apply the accepted ones through **Update**.
