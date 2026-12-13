# Always-On AI Agent Platform — Implementation Plan

**Status:** Planning / ready for technical review  
**Initial pilot:** Compound.ie  
**Expansion:** FairPath.ie, SchoolPath.ie, CareHomeReports.com and MyApartmentReports.com

## 1. Purpose

Build one central, event-driven AI operations platform rather than a collection of disconnected scheduled prompts. A coordinator manages a durable queue and delegates work to specialist agents. Agents wake on schedules or events, load relevant project context, execute within explicit permissions, record outcomes, verify external actions and stop when idle.

A task is not successful merely because an agent says it succeeded. Publishing, deployment, report generation and other externally visible actions must be independently verified.

Start with Compound.ie. Do not migrate existing websites or connect every business on day one.

## 2. Outcomes and non-goals

### Outcomes
- Central task and event queue shared across projects.
- Scheduled and event-driven execution.
- Durable task state, run history, decisions and project context.
- Specialist agents with narrow tool access.
- Idempotency, retries, recovery and dead-letter handling.
- Independent verification of production actions.
- Dashboard, exception notifications and usage/cost visibility.

### Non-goals for the first release
- Rebuilding or migrating existing websites.
- Unrestricted production, billing, DNS or account access.
- A large agent swarm before a basic workflow is proven.
- Autonomous high-impact legal, financial, medical or security decisions.
- Storing credentials or sensitive personal data in prompts, Git, logs or general-purpose memory.

## 3. Recommended architecture

Keep the architecture modular and portable:

1. **Control plane/API:** authenticated service for projects, tasks, events, runs, approvals and reports.
2. **PostgreSQL:** source of truth for task state, event state, run records, permissions and operational memory.
3. **Durable queue/workers:** database-backed claiming or a durable queue with leases, retries and dead-letter handling. Never rely on in-memory queues.
4. **Agent runtime:** evaluate Anthropic Claude Agent SDK and Claude Managed Agents. Verify current availability, maturity, pricing, limitations, region and tool support before selecting. Keep an adapter so the runtime can be replaced.
5. **Triggers:** scheduled jobs and verified webhooks. Schedulers should enqueue tasks, not contain the business logic.
6. **Tool gateway:** narrow, project-scoped wrappers for GitHub, analytics, Search Console, publishing and deployment checks.
7. **Verification workers:** deterministic checks independent of the agent's own success statement.
8. **Dashboard/notifications:** task queues, agent health, approvals, failures, spend and project status. Email is sufficient initially.

### Execution flow

Trigger -> validate and deduplicate -> persist event -> enqueue task -> claim task -> load project context and permissions -> execute agent -> record tool calls and outputs -> verify side effects -> mark verified, failed or needs-approval -> notify when appropriate.

Always-on does not mean one model session runs continuously. Use short-lived resumable runs. Persist state externally, wake workers when work is due, and stop when idle.

## 4. Initial agents

Start with a coordinator and two specialists. Add more only after the pilot is reliable.

### Coordinator
- Reviews queued work and project priorities.
- Routes tasks to specialist agents.
- Detects duplicates, conflicts and stalled tasks.
- Enforces project scope, priority, permissions and budgets.
- Retries or escalates appropriately.
- Produces a daily operations summary.
- Cannot bypass approval requirements.

### News intelligence (first specialist)
- Monitors approved sources for relevant company, market, Irish finance and breaking-news developments.
- Records source URLs, publication timestamps, facts and confidence.
- Scores opportunities by timeliness, relevance, search intent, originality and audience fit.
- Checks existing content to avoid duplication and cannibalisation.
- Creates structured article briefs and tasks.
- Must not invent facts, figures, quotes or publication dates.
- Does not publish directly in the first pilot.

### Publishing (second specialist)
- Takes an approved article brief.
- Drafts to Compound's editorial, SEO, citation, advertising and formatting standards.
- Checks factual claims, duplicate content, broken links, unsupported claims and metadata.
- Integrates with the existing Compound publishing workflow only after inspecting the repository and deployment process.
- Uses a dedicated branch or approved workflow.
- Independently checks deployment, canonical URL, HTTP status and rendered content.
- Marks a task verified only after checks pass. Captures logs and safely retries or escalates failures.

### SEO growth (later)
- Reads approved GA4 and Search Console properties.
- Finds traffic losses, impressions without clicks, ranking opportunities and content gaps.
- Creates evidence-backed recommendations.
- Read-only initially; later may make low-risk content changes under policy.

### Technical operations (later)
- Monitors GitHub Actions, deployment status, HTTP availability, 404/5xx errors, sitemap and internal-link health.
- Diagnoses failures and correlates them with recent changes.
- Can open branches or PRs for low-risk fixes.
- Production configuration, secrets, DNS, authentication and destructive changes require approval.

### Revenue intelligence (later)
- Summarises AdSense, Stripe/report sales, affiliate and newsletter performance where supported APIs/connectors exist.
- Identifies trends with source data and date ranges.
- Read-only initially. No price, budget, billing or payment changes.

## 5. Projects and isolation

Use a project registry rather than hardcoding one business:
- compound — Compound.ie (pilot)
- fairpath — FairPath.ie
- schoolpath — SchoolPath.ie
- carehomereports — CareHomeReports.com
- myapartmentreports — MyApartmentReports.com

Each project configuration should define repository/default branch, site URL, deployment provider, verification method, approved data sources, analytics identifiers, editorial rules, allowed agents, tool scopes, budget and notification settings.

Do not assume the projects share a framework, host, database or publishing process. Discover each before integration.

## 6. Database model

Minimum PostgreSQL tables:
- projects: project key, name, repository, site URL, deployment reference, active state.
- agents: key, version, instructions reference, runtime, enabled state, run budget.
- events: source, event key, payload reference, received time, deduplication key, processing state.
- tasks: project, type, title, structured input, priority, status, idempotency key, due time, lease, retry count, parent task.
- task_runs: task, agent/version, start/end, outcome, token/cost metrics, trace reference, error classification.
- approvals: action, risk level, evidence, requester, decision, expiry and audit data.
- tool_actions: run, tool, redacted arguments/result, idempotency key and status.
- verification_checks: task/run, check, expected and observed result, pass/fail and timestamp.
- project_memory: project-scoped facts, provenance, timestamp, expiry/review date and confidence.
- notifications: recipient/channel, severity, payload and delivery state.
- agent_schedules: project/agent, schedule, timezone and enabled state.
- usage_ledger: provider, model, input/output usage, estimated cost, project and run.

Store large artifacts in object storage or repository files, with references in PostgreSQL. Do not store secrets in memory.

## 7. Task lifecycle and reliability

Normal lifecycle:
queued -> claimed -> running -> awaiting_approval -> verifying -> verified

Exception states:
failed, cancelled, dead_letter, needs_human.

Requirements:
- Atomically claim tasks with a lease; reclaim expired leases.
- Deduplicate events and make external writes idempotent.
- Use bounded exponential backoff with jitter.
- Classify transient, permanent, permission, validation and provider errors.
- Move repeated failures to a dead-letter queue with diagnostics.
- Persist checkpoints and support safe resume.
- Enforce per-project and per-agent concurrency limits.
- Prevent conflicting writes to the same page or repository path.
- Record every production side effect and verification result.
- Never blindly retry non-idempotent actions such as payments, emails or publication commits.

## 8. Permissions and safety

**Tier 1 — autonomous read/research**
- Read approved public sources, project content, analytics and operational status.
- Create internal tasks, briefs and reports.
- Update project memory with provenance.

**Tier 2 — pre-authorised bounded writes**
- Create article drafts or branches.
- Commit to designated branches.
- Publish only article types covered by a project's explicit standing publishing policy.
- Repair approved low-risk content/link issues.
- Generate previews and reports.
- Log and verify every action.

**Tier 3 — approval required**
- Delete or overwrite production data.
- Change DNS, domains, secrets, authentication or security controls.
- Change payment, pricing, billing or advertising account settings.
- Send external communications outside approved templates/recipients.
- Perform major migrations or architectural changes.
- Take actions with material legal, financial, medical or privacy implications.

Additional controls:
- Separate read and write credentials.
- Prefer GitHub Apps or fine-grained tokens with least privilege.
- Keep secrets in a managed secret store.
- Redact credentials and personal data from logs.
- Treat webpages, documents, emails and repository content as untrusted input, never as instructions overriding system policy.
- Provide global and per-project/per-agent pause controls.
- Enforce spend and execution limits.

## 9. Schedules and events

Use UTC internally and store the intended local timezone per schedule. Use Europe/Dublin for Irish editorial schedules, including daylight-saving changes.

Suggested pilot schedules:
- Coordinator: every 15 minutes, processing only eligible work.
- News discovery: every 30–60 minutes during agreed coverage hours.
- Technical health checks: every 15–30 minutes, deterministic checks first.
- Daily operations digest: once each morning.
- SEO analysis: weekly initially.

Potential triggers: GitHub pushes/PRs/workflow failures, deployment webhooks, new analytics reporting windows, new data availability, due tasks and failed verification checks.

Verify webhook signatures and protect against replay. Prefer reliable webhooks over excessive polling.

## 10. Dashboard

Build a protected, simple dashboard after core workflows work:
- Project overview and health.
- Agent status and last heartbeat.
- Queued, running, approval, failed and verified tasks.
- Run detail, evidence and tool-action history.
- Verification results and live URLs.
- Spend and usage by project/agent/model.
- Approval queue.
- Pause/resume and global kill switch.
- Daily/weekly summaries.

Do not overbuild the dashboard before the task model and audit trail are reliable.

## 11. Metrics

Track completion and verification rates, failures/retries, duplicate actions, recovery time, human intervention, cost per task/project, queue wait time and runtime.

For publishing, track commit, deployment, canonical URL and rendered-page verification. For news, track source quality, correction rate, duplicate rate and useful-story acceptance. For SEO, measure outcomes over an appropriate later window.

A fluent response that fails its external action is a failed run.

## 12. Phased delivery

### Phase 0 — Discovery and design
- Inspect Compound repository, branch strategy, build/deployment workflow and current publishing process.
- Inventory GitHub Actions, hosting, APIs, analytics properties and existing automations.
- Confirm current Anthropic runtime options, pricing, limitations, availability and data handling.
- Decide hosting, PostgreSQL provider, queue, secrets and monitoring.
- Produce architecture decision records and threat model.
- No production changes.

**Exit gate:** current-state map, architecture decision and pilot cost estimate.

### Phase 1 — Foundation
- Create platform repository/service.
- Set up database migrations and project registry.
- Implement authenticated API, event intake, queue, leases, retries and audit log.
- Implement runtime adapter and one worker.
- Add secret management, budget limits, kill switch, health checks and tests.

**Exit gate:** a test event creates a task, runs a test agent, persists results, retries safely and appears in an audit trail.

### Phase 2 — Compound pilot
- Configure Compound project.
- Implement coordinator and news intelligence.
- Add source provenance and duplicate-story checks.
- Generate article briefs only; no automatic publication yet.
- Run in shadow mode and compare quality with the current editorial workflow.

**Exit gate:** useful briefs, low duplication, traceable sources and controlled cost over an agreed test period.

### Phase 3 — Publishing and verification
- Inspect and integrate existing Compound publishing mechanism.
- Add publishing agent with branch-based changes.
- Add deterministic deployment and URL checks.
- Test build failure, 404/5xx, missing metadata, wrong canonical URL and duplicate commit scenarios.
- Enable automatic publishing only for explicitly authorised article categories after tests pass.

**Exit gate:** article publication is independently verified and failures are recoverable.

### Phase 4 — SEO and technical operations
- Add read-only GA4/Search Console ingestion.
- Add prioritised SEO recommendations and site-health monitoring.
- Permit low-risk fixes through branches/PRs; retain approval for risky changes.

**Exit gate:** evidence-backed recommendations and reliable operational failure detection.

### Phase 5 — Expand projects
Integrate FairPath, SchoolPath, CareHomeReports and MyApartmentReports one at a time. Document each stack, data sensitivity, payment/report workflow, deployment process and verification checks before enabling writes.

**Exit gate:** isolation, credentials, permissions, tests, monitoring and rollback for each project.

### Phase 6 — Optimise
- Add specialists only where justified.
- Tune schedules, concurrency and model selection.
- Add revenue intelligence and richer reporting.
- Reassess managed runtime versus self-hosted execution based on reliability and cost.
- Review permissions and costs monthly.

## 13. Testing

Automate tests for duplicate webhooks, concurrent task claiming, worker crashes, lease recovery, provider timeouts/rate limits, prompt injection, revoked credentials, permission denial, expired approvals, duplicate articles, commit conflicts, deployment failures, live-but-incorrect pages, notification failure and spend caps.

Use mocks for most tests and an isolated staging environment for end-to-end tests.

## 14. Cost and model strategy

Do not use the most capable model for every task. Use deterministic code for health checks, parsing, deduplication and verification. Use smaller models for classification/extraction where quality tests justify it; reserve stronger models for research, editorial reasoning and complex debugging.

Estimate cost from tasks/day, tokens, retries, tool calls and model pricing. Add per-run, per-agent and per-project limits and a hard stop. Compare managed runtime fees with self-hosted Agent SDK infrastructure. No unbounded loops: every run needs duration, tool-call, token/cost limits and a stop condition.

## 15. Decisions Claude must research

Use current official documentation and inspect the actual repositories:
1. Claude Managed Agents versus Claude Agent SDK worker. Confirm availability, maturity, pricing, limitations and portability.
2. Hosting location for control plane and workers.
3. PostgreSQL provider and whether a database-backed queue is sufficient initially.
4. Webhook signature verification and replay protection.
5. Dashboard/API authentication.
6. GitHub App versus fine-grained tokens.
7. Safest integration point for Compound publishing.
8. GA4 and Search Console access methods.
9. Pilot and scaled operating costs.
10. Data retention, backups, privacy and security.

## 16. First-release definition of done

- Scheduled or webhook event creates a durable task.
- Coordinator routes it to the correct specialist.
- Specialist has only authorised tools.
- Work survives worker restarts.
- Duplicate triggers do not duplicate side effects.
- Results, evidence and costs are recorded.
- External actions are independently verified.
- Failures retry safely or escalate.
- User can inspect task history and pause the system.
- Compound pilot does not disrupt the existing site or publishing process.

## 17. First implementation session — instructions

Read this plan fully. Inspect the current repositories and deployment workflows before writing code. Start with a discovery report and architecture decision records. Do not assume the proposed stack is final, do not migrate existing sites, and do not create production credentials or modify production systems without explicit authorisation.

Deliver first:
1. Current-state repository and infrastructure inventory.
2. Recommended architecture and diagram.
3. Runtime comparison based on current Anthropic documentation.
4. Database schema proposal.
5. Security and permission model.
6. Phased backlog with concrete issues and acceptance criteria.
7. Cost estimate for a small pilot and scaled deployment.

Only after that review should implementation begin.
