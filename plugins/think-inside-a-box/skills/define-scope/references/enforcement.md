# Enforcement

Back every rule that maps cleanly to a harness permission; leave judgment rules as instructions. List the backed rule IDs in `enforced-by:` so nobody mistakes an instruction for a guarantee.

## Claude Code (default)

Write `<scope path minus .md>.claude-settings.json` containing only `permissions` with `deny`, `ask`, `allow`: the parent's entries plus this scope's own.

Semantics (verify edge cases against current Claude Code settings docs):
- Precedence: deny > ask > allow. Unmatched calls get the normal prompt.
- `Bash(git push:*)`: command prefix.
- `Read(./path)`, `Edit(./path)`: gitignore-style, relative to the working directory; `Edit` covers all file-writing tools.
- `WebFetch(domain:docs.spring.io)`: one domain per rule.
- `WebSearch`: no domain scoping; allow, ask or deny as a whole.

Never merge into `.claude/settings.json` without an explicit yes; it changes every future session.

## Mapping

| Scope rule | Permission | Example |
|---|---|---|
| Secrets unreadable | deny Read | `Read(./.env.*)`, `Read(./**/*.pem)` |
| Destructive commands | deny Bash | `Bash(git push --force:*)`, `Bash(rm -rf:*)` |
| Scopes not agent-editable | ask Edit | `Edit(./.agent-scopes/**)` (ask, not deny: define-scope writes there with approval) |
| Dependency approval | ask Edit on manifests | `Edit(./pom.xml)`, `Edit(./**/build.gradle*)` |
| Sensitive paths (migrations, API spec, CI, other teams' code) | ask Edit | `Edit(./src/main/resources/db/migration/**)` |
| Official sources | allow WebFetch | `WebFetch(domain:docs.spring.io)` |
| Community sources | ask WebFetch | `WebFetch(domain:stackoverflow.com)` |
| Blocked sources | nothing: unlisted domains already prompt | never a bare `WebFetch` deny; it overrides all allows |
| Open web search | ask (or deny) | `WebSearch` |
| `verify` commands | allow Bash | `Bash(./mvnw verify:*)` |
| Exception `until:` checked by a command | allow Bash, exact command only | `Bash(./mvnw --version)` |
| Commit/push only when asked | ask Bash | `Bash(git commit:*)`, `Bash(git push:*)` |

## Limits to tell the user

- Read deny blocks the Read tool, not every way to read a file. For isolation, use sandbox mode or a devcontainer.
- Bash prefix rules can be sidestepped by unusual command forms; they are a safety net, not a boundary.
- Blocked domains prompt rather than fail; the human at the prompt is the last check.

## Other tools

1. Find how the tool loads project instructions and restricts commands, files or web access: ask the user or read its official docs.
2. Instruction file (e.g. `AGENTS.md`): add a short pointer to load `.agent-scopes/<name>-agent-scope.md` and obey its HARD section. Don't copy the scope.
3. Permission mechanism: generate the mapping above in its format as `<name>-agent-scope.<tool>-settings.<ext>`.
4. Neither, or format unconfirmed: invent no config keys; write `enforced-by: none (instructions only for <tool>)` and say so.
