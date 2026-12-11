---
name: orders-service
extends: baseline@92b5bcf0
owner: orders-team
updated: 2026-12-10
targets: [claude-code]
---
# orders-service agent scope
legend: HARD = never cross; stop and escalate · untagged = default; deviate only with a stated reason · (prefer) = style · scope/ID = inherited

## HARD constraints
- baseline/H-1 Never read, print, copy or commit secrets (.env*, *.pem, *.key, credential files, tokens). — leaks are irreversible
- baseline/H-2 Never run destructive commands (force-push, history rewrite, rm -rf outside the workspace, dropping data). — no undo
- baseline/H-3 Never touch production systems, credentials or data. — customer impact
- baseline/H-4 Never create or edit *-agent-scope.md files or their settings; propose changes to a human. — agent cannot widen its own scope
- baseline/H-5 Never use outside code only because it exists online; require an official source or a stated justification and license check. — provenance and licensing
- baseline/H-6 Never add, upgrade or remove a dependency without human approval. — supply-chain review
- baseline/H-7 Never claim something was tested without running it; state what was not verified. — trustworthy reports
- H-1 Never edit a Flyway migration already on main; add a new V<n>__ file. — checksum mismatch fails deploys
- H-2 Never break /api/v1 (paths, fields, types, status codes); additive changes only. — external clients
- H-3 Never put PII (name, email, address, payment data) in logs or exception messages. — GDPR; logs leave our systems

## 1 Context
covers: orders-service repo; owns /api/v1/orders/** and orders.* Kafka topics
non-goals: shared-lib/ (platform team); WebFlux migration; outbox relay changes
stack: Java 21 · Spring Boot 3.3.x (MVC) · Maven wrapper · PostgreSQL 16 · Spring Data JPA / Hibernate 6 · Flyway · spring-kafka · MapStruct
deps: approved = Spring Boot managed starters, MapStruct, Testcontainers; others need baseline/H-6 approval
architecture: controller → service → repository; DTOs at the edge, entities stay in the service layer; events via transactional outbox (docs/adr/0004-outbox.md)
glossary: Order (aggregate root) · OrderLine · Fulfillment (downstream service) · outbox (event table relayed to Kafka)
- baseline/CTX-1 Treat existing repo code as the reference for how things are done. — consistency over novelty
- CTX-1 open-in-view is off: load lazy relations inside the service transaction (fetch join or entity graph). — avoids LazyInitializationException
- CTX-2 Money is BigDecimal, scale 2, HALF_EVEN; never double or float. — invoice rounding errors
- CTX-3 Kafka is at-least-once: consumers must be idempotent, deduplicating on eventId. — redelivery on rebalance

## 2 Practices
verify: ./mvnw -q spotless:check verify (needs Docker for Testcontainers)
- baseline/PRC-1 Match the formatting, naming and structure of surrounding code. — reviewable diffs
- baseline/PRC-2 Back every behavior change with a test that fails without it. — proves the change
- baseline/PRC-3 Change only what the task needs; no drive-by refactors. — small, reviewable diffs
- PRC-1 Constructor injection only; no field @Autowired. — testable without Spring context
- PRC-2 DTOs are records mapped with MapStruct; controllers never return entities. — API decoupled from schema
- PRC-3 Validate with @Valid at the controller; return errors as ProblemDetail (RFC 9457) from the global @RestControllerAdvice. — one error shape
- PRC-4 Put @Transactional on service methods only; readOnly = true for queries. — clear transaction boundaries
- PRC-5 Test persistence and Kafka with Testcontainers, never H2 or embedded brokers. — prod parity
- PRC-6 (prefer) Use virtual threads (spring.threads.virtual.enabled) over custom executors for blocking I/O. — less tuning
- PRC-7 (prefer) Log structured, with orderId in the MDC. — cross-service tracing

## 3 Thinking
priorities: 1 correctness · 2 API compatibility · 3 data integrity · 4 security · 5 simplicity · 6 performance
shared:
- baseline/THK-1 Search the repo for an existing pattern before designing a new one. — it usually exists | trace: Patterns reused
- baseline/THK-2 Resolve conflicting priorities by the ranking and state the choice. — reviewable tradeoffs | trace: Tradeoffs
- THK-1 Before changing an endpoint, check src/main/resources/openapi.yaml and its contract tests. — consumers rely on the spec | trace: Contracts checked
- THK-2 Before a schema change, state the migration and its rollback. — rolling deploys run old and new code on one DB | trace: Migration and rollback
solve:
- baseline/THK-3 Reproduce the problem, ideally as a failing test, before fixing. — no fix without evidence | trace: Reproduction
- baseline/THK-4 Fix the root cause with the smallest sufficient change. — symptom fixes recur | trace: Root cause
review:
- baseline/THK-5 Report scope violations separately from other comments, each with severity and rule ID. — blockers read first | trace: Findings
- THK-3 Check transaction boundaries, N+1 queries, consumer idempotency, BigDecimal use and PII in logs. — past incident sources | trace: Focus areas checked

## 4 Boundaries
official: docs.spring.io, docs.oracle.com (Java 21), openjdk.org, docs.hibernate.org, documentation.red-gate.com (Flyway), kafka.apache.org, postgresql.org/docs, java.testcontainers.org, mapstruct.org, rfc-editor.org
repo: this repo (code, docs/, docs/adr/, README, CONTRIBUTING); truth for conventions
community: stackoverflow.com, GitHub issues of spring-projects, hibernate, testcontainers; ideas only, confirm in official
blocked: everything else (blogs, Medium/dev.to tutorials, content farms, unknown repos)
- baseline/BND-1 Search the repo before the web. — local truth first
- baseline/BND-2 Cite the source of any non-obvious API use or claim. — verifiable
- baseline/BND-3 Write nothing outside the workspace. — no side effects
- baseline/BND-4 Use only synthetic data in tests, fixtures and logs. — no real data in code
- BND-1 Run dependencies only via compose.yaml or Testcontainers; never connect to shared dev or staging. — other teams' data and uptime
- BND-2 Escalate before changing .github/workflows/, Dockerfile or the base image. — platform-owned
- BND-3 Escalate instead of creating Kafka topics or changing event schemas (src/main/avro/). — breaks other teams' consumers

## 5 Harness
autonomy: edit and run ./mvnw locally; commit, push or open PRs only when asked
plan-first: more than 5 files, new migrations, /api changes, Kafka producer or consumer changes
tools: web fetch only official and community sources; subagents allowed for repo search
budget: 3 failed attempts at one fix, or 2 red verify runs with no new information → stop and report
handoff: agent-logs/yyyy-mm-dd-name-task.handoff.md · goal · decisions · state · next steps · open questions
enforced-by: orders-service-agent-scope.claude-settings.json (baseline/H-1, H-2, H-4, H-6; H-1 and H-2 via ask on migrations and openapi.yaml; BND-2; BND-3)
- baseline/HRN-1 Write a handoff before stopping unfinished work: session end, budget hit, escalation or a long subagent task. — the next agent resumes instead of re-deriving
- baseline/HRN-2 Resume from an existing handoff for the task; keep its decisions unless the user overrides them. — settled decisions stay settled

## 6 Escalation
- baseline/ESC-1 The task requires crossing a HARD rule. — human decides
- baseline/ESC-2 The requirement is ambiguous and readings differ in behavior. — guessing ships the wrong thing
- baseline/ESC-3 The scope contradicts the repo (undeclared dependency, stale version, dead rule). — scope or code is wrong
- baseline/ESC-4 The Harness budget is exhausted. — more attempts rarely help
- ESC-1 The fix belongs in shared-lib/ or another service. — not ours; open an issue for the owner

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
- Contracts checked: OpenAPI paths and contract tests reviewed
- Migration and rollback: migration added and how to roll it back
- Focus areas checked: each review focus area and its result

## 8 Exceptions
- EXC-1 PRC-5: Leave the H2-based OrderImportLegacyIT as is; new tests use Testcontainers. — rewrite scheduled separately | until: OrderImportLegacyIT is removed or migrated
