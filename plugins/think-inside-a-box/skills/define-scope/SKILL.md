---
name: define-scope
description: Guides an engineer through defining an "agent scope", a concise NAME-agent-scope.md file that defines how an AI coding agent works in a repo. It covers tech stack, coding practices, how to think and prioritize, hard constraints, allowed and blocked knowledge sources, environment and action limits, harness autonomy, escalation triggers, required traces and time-limited exceptions to rules, plus generated Claude Code permission settings that enforce what can be enforced. Scopes can inherit from a parent scope (a baseline ships with the skill). Use this whenever someone wants to set guardrails, rules, scope, a rulebook, an onboarding checklist or a "mode" for an agent in a codebase, restrict which websites or sources an agent may use, write down team conventions for AI agents, add an exception to a rule, or create, update, extend or re-sync a scope, even if they never say "scope". The scopes it writes are consumed by the work-in-scope skill.
argument-hint: "[guided|auto] [scope-name]"
---

# define-scope

Turn what an engineer knows implicitly about a repo into a short scope file an agent will follow.

A scope works only if it is **short** (it's read in full before every task, and long scopes get skimmed) and puts **HARD rules first** (so no model misses them). Every step below serves those two goals.

**Only a human starts this skill.** If an agent's own reasoning invoked it mid-task (for example, work-in-scope hit a limit), write nothing. Report the needed change instead; an agent must not widen its own scope.

## Guided or auto

Arguments: `$ARGUMENTS`

- **Guided** (default): the engineer shapes every entry. Claude proposes; the engineer accepts, edits, drops or adds, through dialogs (see "Entry dialog").
- **Auto**: Claude decides from the repo and the prompt, asks only what it must, and shows the result at the end.

Pick the first that applies: the argument `guided` or `auto`; a clear statement that the user can't answer questions ("use your judgment", "I'm in meetings") → auto; otherwise guided. Say which one is in use in one line.

**Status line**: end every message while this skill runs, in both modes, with a rule and one line, after all other text (before a dialog, if one follows):

```
---
▣ define-scope · guided · orders-service · step 5/8 Build · Boundaries (5 of 8) · 92/120 lines · HARD 10/10
```

Fields: mode, scope name (once known), step number and name, section and its position during step 5 (HARD 1, Context 2, Practices 3, Thinking 4, Boundaries 5, Harness 6, Escalation 7, Exceptions 8), line and HARD counts from the draft (once it exists). The last message says `▣ define-scope · done` or `▣ define-scope · paused: <reason>`.

## Files

- `references/agent-scope-format.md`: format, severity, inheritance, budgets. Read in full before drafting.
- `examples/orders-service-agent-scope.md` and its `.claude-settings.json`: a finished child scope (Java 21 / Spring Boot). Match its density.
- `references/discovery.md`: what to read in the repo (step 4).
- `references/enforcement.md`: settings generation (step 8).
- `assets/baseline-agent-scope.md` and its `.claude-settings.json`: the shipped parent.
- `scripts/check_agent_scope.py`: validator and hash tool.

## Workflow: new scope

### 1. Set up (first time in a repo)

If `.agent-scopes/` is missing: create `.agent-scopes/` and `.agent-scopes/local/`, offer to copy the baseline scope and its settings from `assets/` into `.agent-scopes/` (the team's to edit; default parent of every scope), and add `.agent-scopes/local/` and `agent-logs/` to `.gitignore`.

### 2. Identity

If a draft exists in `.agent-scopes/local/` (see "Draft"), offer to resume it and skip to the first unfinished section.

Propose defaults and confirm:
- **Mode**: new or update (see "Update"). An argument naming an existing scope means update.
- **Name**: lowercase-kebab, not already used in `.agent-scopes/` or `.agent-scopes/local/`.
- **Team or personal**: `.agent-scopes/` or `.agent-scopes/local/`.
- **Parent**: `baseline` unless another scope fits better. Guided: offer every existing scope as an option, and `none`.
- **Targets** (AI tools to support): `[claude-code]` unless stated.

### 3. Brain dump (guided)

Ask this before reading the repo, as its own message (combine it with step 2's questions if you like, but never with discovery results), in plain text: "What do you already want in this scope? Paste anything, rough is fine, or say skip." Sort each item into its section as a `yours` entry. Ask nothing about them yet; they get their dialog in step 5.

### 4. Discover

Read the repo per `references/discovery.md` (read-only), including its "Defects" checks. Record what it finds as `detected` entries. Contradictions (versions, docs vs code): guided, ask about each before step 5, each with a proposed answer; auto, use the value the build files and CI agree on and list the contradiction as a follow-up (pick neither only when build files or CI disagree among themselves).

A repo defect that keeps a rule or fact from applying as written (a broken build command, a documented pattern not built yet) becomes a `suggested` exception for section 8, with `until:` the fix. Any other fix outside the scope (a stale `CLAUDE.md`) is a follow-up for step 8.

### 5. Build each section

Go through the sections in scope order: HARD, Context, Practices, Thinking, Boundaries, Harness, Escalation, Exceptions. Traces follow from the THK rules.

| Section | Intro | Ask the engineer |
|---|---|---|
| HARD | What must never happen, even once | What would be a disaster even once? Suggest from discovery: applied migrations (`db/migration/`) are immutable; published API specs (`openapi.yaml`, versioned paths) stay compatible; PII columns stay out of logs. |
| Context | What the system is, and its pitfalls | What has bitten the team? What should an agent leave alone even if it looks wrong? |
| Practices | How good code looks here | Conventions not visible in config? What does "done" mean beyond green tests? |
| Thinking | How the agent decides | How do you rank goals when they conflict? How do you debug? What do you check first in a PR? |
| Boundaries | Which sources and environments are allowed | Trusted sources beyond official docs? Off-limits environments, data or paths? |
| Harness | How much the agent does without asking | What may it do without asking? When must it plan first, or give up? |
| Escalation | When the agent stops and asks | When would you rather be asked than told? |
| Exceptions | Approved, temporary carve-outs from one rule each, ending `until:` an event or date | Does any rule above not apply yet, or not everywhere? Until when? |

**Guided**, for each section:
1. **Intro and ask** (plain text): the intro in one line, then the ask. The engineer may answer with any number of rules, one per line, or "none". Each becomes a `yours` entry. "none" means no additions only; it never accepts or rejects suggestions, which only the menu does. If one message holds both the ask and the menu, read a lone "none" as no additions and ask the menu again.
2. **Show** the section (format under "Entry dialog"): `yours`, `detected` and `suggested` entries, each compressed (see "Compress"), plus inherited rules once, read-only. Suggest only what the repo and the engineer haven't settled, each with its evidence.
3. **Menu** (AskUserQuestion, multiSelect): **Accept all · Edit entries · Skip section**; in an update, **Apply changes · Edit entries · Skip section**, with the change in each option's description ("Remove CTX-4"). The question says: "To add rules, type them under Other, one per line; start an exception with `except:`." An exception typed in any section goes to Exceptions, aimed at the rule it names. With no entries to act on, skip the menu and go to the review.
4. **Dialogs**: Edit runs the entry dialog for every entry in the section; each new rule gets one too.
5. **Review**: show the section exactly as it will be saved, then ask **Approve · Change**. After a Skip, name any parent placeholder facts left unset (`domains set per scope`). Approve: save it to the draft and go on. Change: ask what to add or remove, return to 3, then review again.

**Auto**: keep `yours` and `detected` entries, add suggestions only where the repo gives evidence, and move on. Add exceptions only for repo defects found in step 4.

Changing an inherited rule takes an override (step 6).

### 6. Merge and validate

Flatten with the parent per agent-scope-format.md "Inheritance". If the engineer wants to loosen an inherited HARD rule, explain that only the parent can change it, and offer to note it as a proposed parent change. Set `extends: <parent>@<hash>`, then run until it passes:

```bash
<py> -I scripts/check_agent_scope.py --hash .agent-scopes/<parent>-agent-scope.md
<py> -I scripts/check_agent_scope.py .agent-scopes/<name>-agent-scope.md --parent .agent-scopes/<parent>-agent-scope.md
```

Validate the draft by copying it, comments removed, to a temp folder as `<name>-agent-scope.md` (the checker reads only that suffix).

`<py>` is the first of `python3`, `python`, `py -3` whose `--version` prints `Python 3`. If none does, tell the user once: "Python 3 not found: format check skipped. Install Python 3 and re-run define-scope to validate." Then set `extends: <parent>@unverified` and continue.

Then do a final cut pass over the scope's own lines (inherited lines are verbatim): apply the cut test from "Writing" to every line, and resolve each `WARN` the validator printed. In guided mode, each cut of a `yours` line is a proposal for the engineer to accept.

### 7. Enforce

Per `references/enforcement.md`, write the settings file next to the scope (parent's entries plus the scope's own, including an exact allow for each exception whose `until:` is checked by a command), fill in `enforced-by:`, and tell the user which rules are enforced and which are instructions only.

### 8. Review and hand off

Show the scope and settings: in auto mode, in full; in guided mode, a summary (counts, own rule IDs, exceptions) plus every line changed since the section reviews (such as `enforced-by:`), with the path of the full file. Write files only after confirmation, then offer to delete the draft. Then:
- List the follow-ups (fixes outside the scope that no exception tracks) and, in auto mode, any rule left out for conflicting with the parent.
- Offer to merge the settings into `.claude/settings.json` (team) or `.claude/settings.local.json` (personal). Do it only on an explicit yes.
- Offer to add this pointer, so every session picks up the scope without being told: team scope → `CLAUDE.md` (and `AGENTS.md` if present); personal scope → `CLAUDE.local.md`. Add it only on an explicit yes:
  `- Work within .agent-scopes/<name>-agent-scope.md: use the work-in-scope skill by default and apply the scope to every action.`
- Team scope: remind them to commit it; work-in-scope distrusts a team scope with uncommitted changes.
- Usage: `/think-inside-a-box:work-in-scope <name>` (or "use the <name> scope") to solve an issue or review a PR.

## Compress

Rewrite every entry as `- ID Rule. — reason` (or a `key: value` fact) following agent-scope-format.md "Writing". Do this yourself; the engineer should never have to ask for shorter text. Then check:
- **HARD candidate**: does it have legitimate exceptions? If yes, it is DEFAULT (moves out of HARD), and each exception goes in section 8. HARD rules never get exceptions.
- **Workaround for a repo defect** ("./mvnw is broken, so…"): write it as an exception to the rule or fact it bends, `until:` the fix, not as a rule. It then expires instead of going stale.
- **Exception**: names one target, says what applies instead, and has an `until:` an agent can check (an event in the repo) or a date. One that should last forever is a rule change instead.
- **Thinking rule**: what would show it was followed? That becomes its trace; with no answer, propose dropping it.
- **No reason given**: propose one and mark it as yours to rewrite ("reason added by Claude").
- **Conflicts with an inherited rule**: an inherited HARD rule is never overridden. Any other conflict needs the engineer's approval and becomes a `- parent/ID override:` line with a reason, or a narrower rule that doesn't conflict.
- **Description vs instruction**: what the stack *is* goes in facts; what to *do* goes in rules.
- **Over budget**: link docs, move shared rules to a parent, or split. Don't let it grow.

Guided: each check is a question in that entry's dialog, and the engineer decides. A `yours` entry that fails the cut test or repeats the parent gets a stated reason and a proposed fix, never a silent cut. Auto: decide yourself, leave out any rule that conflicts with an inherited one, and list what you left out in step 8.

## Entry dialog (guided)

Show a section like this. Own IDs start at 1 in each section, after the inherited ones (agent-scope-format.md "Line types"). Count lines and HARD rules from the draft, not by estimate: after each save, run the checker on the draft with comments removed (step 6) and use its line count; never write `~`.

```
CONTEXT · own rules 3/7 · scope 82/120 lines · HARD 10/10
 inherited (read-only): baseline/CTX-1 Treat existing repo code as the reference.
 1 [detected]  stack: Java 21 · Spring Boot 3.3.x
 2 [suggested] CTX-1 Keep open-in-view off. — lazy loads hide N+1 queries
 3 [yours]     CTX-2 Leave the payments adapter alone. — owned by payments team
```

Ask about entries up to 4 per AskUserQuestion call:
- Question: the entry, its source and, for a suggestion, its evidence in one clause. For a HARD entry, add: "Any legitimate exceptions? If so, it moves out of HARD as DEFAULT."
- Options for a rule: **Keep**, the two severities it doesn't have, **Drop**. "Other" takes a rewrite, a move ("move to BND") or an exception (`except: … until …`).
- Options for an exception: **Keep**, **Drop**. "Other" takes a new `until:` or a rewrite. An exception aimed at a HARD rule: offer to move that rule out of HARD, or drop the exception.
- A choice that raises a follow-up question (how far a rule reaches, an override) gets its own question in the same call.
- Compress a rewrite and show it in the section review.

Ask free text (the brain dump, the ask in step 5) in plain text. Without AskUserQuestion, ask every choice as numbered text. If a dialog comes back unanswered, change nothing: ask the same question in plain text and end with `▣ define-scope · paused: <question>`.

## Draft

Guided mode keeps the work in progress in `.agent-scopes/local/<name>.scope-draft.md` (gitignored; the name keeps it out of scope lookups). It is the scope file itself, flattened with the parent, plus HTML comments:
- a progress line under the front matter: `<!-- draft · HARD 10/10 · 93/120 lines · done: HARD, Context -->`;
- a status on each section heading: `## 2 Practices <!-- done -->`, `<!-- pending -->`;
- a source on each own line: `<!-- yours -->`, `<!-- detected -->`, `<!-- suggested -->`;
- a `<!-- follow-ups: ... -->` line for fixes outside the scope.

Saving the scope removes the comments. Then:
- Write the draft after each approved section, and update its progress line (counts from the checker, sections done) in the same write.
- Re-read it before each section and before step 6. The engineer may edit it at any time; their edits win over anything remembered from the session.
- Resume from it when it exists at the start (step 2).

## Update

Start with: **"What needs updating?"** Options: **Rules · Exceptions · Re-sync with parent · Learn from traces**; "Other" takes free text. Then:

- **Rules** (add, change or remove): run step 5 on the affected sections only. In guided mode, run the section flow on each affected section, with the entry dialog for changed and new entries and a review before saving. Then steps 6–8, and bump `updated:`.
- **Guided update shortcuts**: if the request already says what to change ("turn CTX-4 into an exception"), skip each section's intro and ask, and show the changes. Sections touched by one update may share a dialog call (one question each, up to 4) for the menu and for the review.
- **Exceptions**: run step 5 on section 8. Mark each exception whose `until:` is met (the event is visible in the repo, or the date has passed) and propose removing it; offer to renew or remove the others.
- **Re-sync** (parent changed or `extends` is `@unverified`; the validator reports `STALE`): rebuild inherited parts from the new parent, keep the child's own rules and overrides, show changed inherited HARD rules first, update the hash, validate.
- **Learn from traces**: first ask permission, naming the `agent-logs/` files you will read; traces can hold command output. Look for repeated deviations with the same reason, escalations, drift flags, proposed exceptions and void exceptions. Propose each as a compressed rule change or exception with the trace lines behind it; in guided mode each one gets an entry dialog. Apply the accepted ones as an update.

For every update:
- Keep IDs permanent (agent-scope-format.md "Line types"): reword in place; new rules take the next free number; never reuse a removed ID.
- Before writing, show the change summary, HARD changes first: put the current scope (`git show HEAD:.agent-scopes/<name>-agent-scope.md`, or a copy if uncommitted) and the draft in two temp folders under the same file name, then run `<py> -I scripts/check_agent_scope.py <draft> --previous <current>`. Without Python, list the changes yourself.
- Regenerate the settings file and `enforced-by:` whenever a rule they back, or an exception's `until:` command, is changed, added or removed, so nothing stale stays enforced and nothing new goes unenforced.
- Updating a parent: scopes that extend it report `STALE` on their next validation; tell the user.
