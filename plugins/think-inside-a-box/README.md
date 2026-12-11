# think-inside-a-box

Give your AI coding agent a clear scope, the same way you give a new engineer an onboarding checklist.

> **Preview (0.x).** The scope format may still change. See [CHANGELOG](CHANGELOG.md).

## The problem

A new engineer learns many rules on their first days: which libraries we use, which commands are dangerous, which code they must not change, which websites to trust. Most of these rules are never written down.

An AI agent does not know these rules. It may copy code from a random blog, add a new library, or change a database migration that is already in production.

## The solution: an agent scope

An **agent scope** is a short Markdown file in your repo, for example `.agent-scopes/orders-service-agent-scope.md`. It tells the agent:

| Part | Question it answers |
|---|---|
| HARD constraints | What must never happen? (always at the top) |
| Context | What is this system? Stack, architecture, known pitfalls |
| Practices | What does good code look like here? |
| Thinking | How should the agent decide? Priorities, how to investigate, what to check in review |
| Boundaries | Which sources may it use? Which actions and environments are off-limits? |
| Harness | How much may it do without asking? When must it plan first or stop? |
| Escalation | When must it stop and ask a human? |
| Traces | What evidence must it leave behind? |
| Exceptions (optional) | Which rule doesn't apply yet, and until when? |

Every rule is one line with a short reason:

```markdown
- H-1 Never edit a Flyway migration already on main; add a new V<n>__ file. — checksum mismatch fails deploys
- PRC-1 Constructor injection only; no field @Autowired. — testable without Spring context
```

See a complete example: [orders-service-agent-scope.md](skills/define-scope/examples/orders-service-agent-scope.md) (Java 21, Spring Boot).

## The two skills

**define-scope** helps you write a scope. It reads your repo first (build files, CI, configs, code), so it asks only what it cannot detect. Then it asks you about the rules nobody writes down. It keeps every rule short and puts hard rules at the top. It also creates Claude Code permission settings, so some rules are enforced by the tool, not only by the instructions.

**work-in-scope** makes the agent work within a scope when it:
- solves an issue or bug, or
- reviews a pull request.

It checks the scope first, follows its rules, stops and asks when a rule would be broken, and writes a short trace file to `agent-logs/` so you can see which rules it used. If work stops unfinished, it writes a handoff file, and the next session or subagent picks up from there.

## Install (Claude Code)

```text
/plugin marketplace add devinderKashyap/agent-skills
/plugin install think-inside-a-box@devinderkashyap-agent-skills
```

**Requirements:** `git`. Python 3 is optional: define-scope uses it to check the scope format. Without it, define-scope skips the check and tells you. work-in-scope does not use Python.

## Quick start

1. In your repo, run `/think-inside-a-box:define-scope`. Start with whatever rules you already know, then accept, edit or drop each entry it proposes (see [Guided or auto](#guided-or-auto)).
2. Review the scope, then commit `.agent-scopes/` so your team shares it. If you accept define-scope's offer to add one line to `CLAUDE.md`, every session uses the scope without being told.
3. Ask for work as usual, or name the scope:
   - `/think-inside-a-box:work-in-scope orders-service fix issue #412`
   - `review PR 87 using the orders-service scope`
4. To change a scope later, run `/think-inside-a-box:define-scope <name>`. It asks what needs updating (rules, exceptions, re-sync with the parent, or lessons from traces), walks you through the changes and shows them before saving. If you ask, it can also suggest changes based on the agent's trace files.

## Guided or auto

define-scope takes an optional first argument:

| Run | You get |
|---|---|
| `/think-inside-a-box:define-scope` or `... guided` | Guided (default). You list the rules you already know, then go section by section. Each section starts with a short intro and a question for you; then you accept Claude's entries, edit any of them in a dialog (keep, change severity, rewrite, drop), add as many rules as you like, and approve the section before it is saved. A status line at the end of each reply shows the step, section and progress. |
| `/think-inside-a-box:define-scope auto` | Claude decides from the repo and your prompt, and shows the finished scope for approval. Also used when you say you can't answer questions. |

Add a scope name to update that scope, for example `/think-inside-a-box:define-scope guided orders-service`.

### Extending a scope

Any scope can be the parent of a new one, not only the baseline. For example, a team scope `orders-service` extends `baseline`, and your personal scope extends `orders-service`. When define-scope asks for the parent, pick the scope to build on.

- The new scope copies all of its parent's rules, including the rules the parent inherited. You can read it on its own.
- It can add rules and tighten them. It can loosen a parent's non-HARD rule only with an `override:` line and a reason, and it can never weaken a HARD rule.
- When the parent changes, the child is reported as stale. Run `/think-inside-a-box:define-scope <child-name>` and choose **Re-sync with parent**.

### Drafts

In guided mode, each section you approve is saved to `.agent-scopes/local/<name>.scope-draft.md` (not committed). The draft is the scope itself, with HTML comments that show progress (sections done, line and HARD counts) and where each rule came from.
- **Edit it yourself** in your editor at any time, for example to add rules in bulk. Your edits win: define-scope re-reads the draft before each section.
- **Resume later**: if the session stops, run define-scope again and accept the offer to resume.
- **Not a scope yet**: agents never load a draft. When you approve the final scope, define-scope offers to delete it.

## Main ideas

- **A baseline scope is included.** It holds common rules: do not read secrets, do not force-push, do not add dependencies without approval, do not trust code just because it is online. New scopes build on it.
- **Scopes can extend other scopes**, not only the baseline (see [Extending a scope](#extending-a-scope)). A child scope can add or tighten rules. It can never weaken a HARD rule from its parent.
- **Team or personal.** Team scopes live in `.agent-scopes/` and are committed. Personal scopes live in `.agent-scopes/local/` and are not committed.
- **Exceptions are explicit and temporary.** When a rule can't apply yet (the outbox table isn't built, the build wrapper is broken), define-scope records an exception that names the rule, what to do instead and `until:` when. The agent applies it only while that condition holds, then follows the rule again and tells you the exception can go. HARD rules never get exceptions: a rule that needs one isn't HARD.
  ```markdown
  - EXC-1 PRC-2: No outbox table yet; escalate before publishing events. — ADR 0004 not built | until: a migration creates outbox
  ```
- **The agent cannot change its own scope.** Only a human edits scopes. The agent can propose an exception in its trace; define-scope offers it to you.
- **Short on purpose.** The agent reads the whole scope before every task, so a scope stays around 100 lines.

## Files created in your repo

```text
.agent-scopes/
  baseline-agent-scope.md                          shared rules for all scopes
  <name>-agent-scope.md                            your agent scope
  <name>-agent-scope.claude-settings.json          permissions that enforce some rules
  local/                                   personal scopes and drafts (not committed)
agent-logs/                                trace and handoff files (not committed)
```

## Other AI tools

A scope is plain Markdown, so any agent can read it. define-scope can add a pointer to the scope in your tool's instruction file (for example `AGENTS.md`). Automatic enforcement is generated for Claude Code; for other tools, rules are enforced only if that tool has a permission system.

## Security

- **work-in-scope runs no code of its own.** It uses `git` and standard shell tools to read scopes and check hashes.
- **define-scope runs one Python script**, `scripts/check_agent_scope.py`. It uses only the standard library, runs in isolated mode (`python -I`), never uses the network, and reads only files named `*-agent-scope.md`.
- **Your settings stay yours.** Generated permission settings and the `CLAUDE.md` pointer line are added only after you say yes.
- **An agent never edits a scope.** In a review, the scope comes from the base branch, so a PR can't loosen the rules it is judged by.

## License

MIT. See [LICENSE](LICENSE).
