# Discovery

Every fact detected here is a question not asked. Read only; never build or install.

| Look at | Files | Feeds |
|---|---|---|
| Language versions | `pom.xml` (`java.version`, `maven.compiler.release`), `build.gradle*` (toolchain), `.java-version`, `.sdkmanrc`, `.tool-versions`, `.nvmrc`, `package.json` engines, `pyproject.toml`, `go.mod` | `stack` |
| Frameworks, libraries | manifests, lockfiles, Spring Boot parent/BOM | `stack`, `deps` |
| Build, test, lint | `mvnw`/`gradlew`, plugins (spotless, checkstyle, jacoco, failsafe), `package.json` scripts, `Makefile` | `verify` |
| CI gates | `.github/workflows/*`, `.gitlab-ci.yml`, `Jenkinsfile` | `verify`, `plan-first` |
| Local environment | `compose.yaml`, `docker-compose*.yml`, `Dockerfile`, `.devcontainer/`, `.env.example` | BND environment rules |
| Architecture | package layout, modules, `README`, `docs/`, `docs/adr/` | `architecture`, CTX pitfalls, `repo` source |
| Conventions | `.editorconfig`, formatter/linter config, `CONTRIBUTING.md`, 2–3 representative classes and their tests | PRC rules |
| Data | `db/migration/`, Liquibase changelogs, ORM settings (`open-in-view`, `ddl-auto`) | HARD migration rule (applied migrations are immutable), CTX pitfalls |
| API contracts | OpenAPI specs, versioned paths, contract tests | HARD compatibility rules |
| Existing agent rules | `CLAUDE.md`, `AGENTS.md`, `.cursor/rules`, `.github/copilot-instructions.md`, `.claude/settings.json` | import rather than re-ask; flag contradictions |
| Ownership | `CODEOWNERS` | `owner`, `non-goals` |

For other stacks, find the equivalent signals.

## Only the engineer knows

Spend the interview here: pitfalls, priority ranking, non-goals and other teams' territory, escalation triggers, PR review focus, trusted sources beyond official docs, off-limits environments and data.

## Defects

Things that keep a rule or fact from applying as written. Each becomes a proposed exception with `until:` the fix (SKILL.md step 4). Read, never run:
- **Build wrapper**: open `mvnw`/`gradlew`; the wrapper jar or properties it needs (`.mvn/wrapper/`, `gradle/wrapper/`) exist.
- **Docs vs code**: open every ADR and doc rule (`docs/adr/`). For each table it names, grep `db/migration/` for its `CREATE TABLE`; for each topic or class, grep config and code. Missing → defect.
- **CI**: files and scripts CI commands call exist.

## Contradictions to raise

Version mismatches across build, CI and Dockerfile; `CLAUDE.md` vs actual code; duplicate dependency declarations.
