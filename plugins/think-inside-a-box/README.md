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

1. In your repo, run `/think-inside-a-box:define-scope` and answer the questions.
2. Review the scope, then commit `.agent-scopes/` so your team shares it. If you accept define-scope's offer to add one line to `CLAUDE.md`, every session uses the scope without being told.
3. Ask for work as usual, or name the scope:
   - `/think-inside-a-box:work-in-scope orders-service fix issue #412`
   - `review PR 87 using the orders-service scope`
4. To change a scope later, run define-scope again. It shows what changed before saving. If you ask, it can also suggest changes based on the agent's trace files.

## Main ideas

- **A baseline scope is included.** It holds common rules: do not read secrets, do not force-push, do not add dependencies without approval, do not trust code just because it is online. New scopes build on it.
- **Scopes can extend other scopes.** A child scope can add or tighten rules. It can never weaken a HARD rule from its parent.
- **Team or personal.** Team scopes live in `.agent-scopes/` and are committed. Personal scopes live in `.agent-scopes/local/` and are not committed.
- **The agent cannot change its own scope.** Only a human edits scopes.
- **Short on purpose.** The agent reads the whole scope before every task, so a scope stays around 100 lines.

## Files created in your repo

```text
.agent-scopes/
  baseline-agent-scope.md                          shared rules for all scopes
  <name>-agent-scope.md                            your agent scope
  <name>-agent-scope.claude-settings.json          permissions that enforce some rules
  local/                                   personal scopes (not committed)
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
