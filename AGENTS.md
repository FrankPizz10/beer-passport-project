# AGENTS.md

Instructions for any AI coding agent working on BeerPassport. These apply whether you are ChatGPT, Claude, Codex, GitHub Copilot, a local coding agent, or any other tool. They are portable: no provider-specific commands unless a documented workflow requires them.

## Engineering workflow reference

Use [docs/ENGINEERING_WORKFLOW.md](docs/ENGINEERING_WORKFLOW.md) as the concise onboarding and operations map when relevant; consult [docs/cli.md](docs/cli.md) for authoritative `bp` command syntax. Read only the sections needed for the assigned task.

## Mobile verification policy

For native acceptance, follow the [mobile verification policy](docs/ENGINEERING_WORKFLOW.md#mobile-verification-policy). It governs when device, text-size and accessibility checks are due, including when repository guidance still prescribes iPhone 17e or maximum text for every PR. Preserve repository ownership, safety and implementation standards. The [Heritage plan](product/redesign/Heritage_2.0_Implementation_Plan.md) schedules deferred QA.

## Agent execution lifecycle

Before implementation, run `./bp worktree preflight` and create the checkout
with `./bp worktree create`. Use a persistent user-owned root approved by
Safe Git and the active sandbox. Never create implementation worktrees in
temporary directories or broaden an allowlist to resolve a refusal. Use the
read-only recovery plan for an existing restricted checkout. See
[worktree operations](docs/agent-worktrees.md). Cleanup requires explicit
owner approval and exact-path confirmation.

For each assignment, follow [the lifecycle in the engineering workflow](docs/ENGINEERING_WORKFLOW.md#agent-execution-lifecycle). Start supported workspace, readiness, verification and check operations with `./bp`; resolve the target repository's pinned runtime once; keep the acceptance checklist bounded; and stop when the deliverable and required evidence are complete. Direct commands are for targeted checks or unsupported `bp` operations; record why a command bypassed `bp`.

Use `/goal` for substantial implementation with meaningful dependencies or persistence. State bounded acceptance criteria and an explicit completion condition, resume from durable progress after interruption, and do not expand scope after completion. Use normal prompts for documentation, reviews and small changes.

## Before starting substantial work

1. Read `README.md`, `PROJECT_CONTEXT.md`, and `CURRENT_STATE.md` in this repository.
2. Read the relevant portions of `ROADMAP.md`, `REPOSITORIES.md`, and `ARCHITECTURE.md` for the task at hand.
3. Read the affected repository's own README and documentation.
4. Check `TECHNICAL_DECISIONS.md` and `decisions/` before proposing architectural changes.

## Working rules

- **Verify assumptions against actual source code.** Do not trust your memory of the codebase or of this documentation over what the code says. If this documentation and the code disagree, note the discrepancy.
- **Identify the relevant repositories and their dependencies** before proposing cross-repository changes. BeerPassport spans five repositories; a change in one often affects others.
- **Scope tightly.** Avoid unrelated refactors, new dependencies, and speculative infrastructure (no Redis, Kubernetes, microservices, or event-driven systems unless a task explicitly requires them).
- **Never expose secrets.** Do not print, log, or commit credentials, tokens, private keys, or environment-specific configuration. If you find a secret committed to a repository, report it; do not spread it.
- **Git hygiene (Frank, 2026-10-26).** Only commit code and material that needs to be shared or is important to the repo. Generated outputs (test runs, script outputs, CSVs, run artifacts) stay local and are covered by `.gitignore`; if something can be local, it is. Environment files (`.env` and variants) are never committed.
- **Committed-secret protocol (Frank, 2026-10-26).** If a secret is ever committed, by anyone, flag it to Frank immediately. Frank rotates the secret first, because a committed secret is compromised even after history is rewritten; then the agent provides the history-rewrite steps (for example `git filter-repo` plus force push) as a follow-up.
- **Never modify production data, deploy services, or perform destructive operations** without explicit authorization from Frank.
- **Prefer focused branches and reviewable changes.** One task, one branch, one pull request; conclude every change to an existing repository with a PR for Frank's review. Do not push directly to `main`.
- **Run the relevant tests** and report exactly which tests passed, failed, or were not run. Do not claim broader coverage than you ran.
- **Testing placement (Frank, 2026-10-27).** For each suite, decide where it runs: tests that will run repeatedly or guard against regressions belong in the CI workflow; one-off verifications and reports may run locally. Every PR description includes a brief test report: what ran, where it ran (CI or local), and the result.
- **Never claim a change was implemented, tested, or deployed without evidence.** Link the branch, commit, or test output.
- **Follow the relaunch constraints:** approximately $0-15/month infrastructure target, no manual SQL for routine catalog work, backward-compatible API changes, lawful image/data provenance.
- **Respect privacy rules:** user data access is governed by server-side authorization and the privacy/visibility rules in `PROJECT_CONTEXT.md`. Do not widen data exposure.

## Documentation duty

- When your work changes the architecture, roadmap, decisions, or project state, update this hub: `ARCHITECTURE.md`, `ROADMAP.md`, `TECHNICAL_DECISIONS.md`, or `CURRENT_STATE.md` as appropriate.
- Record durable architectural or product decisions in `decisions/` using the convention in `decisions/README.md`.
- Record external research in `research/` with sources and dates, per `research/README.md`.
- For substantial cross-repo tasks, write an implementation brief in `issues/` per `issues/README.md`.
- Distinguish verified facts from proposals and open questions. Do not present an unapproved recommendation as an accepted decision, and do not mark work complete that is not done.

## Handoff

When your session ends, leave a handoff using `templates/session-handoff-template.md`: what you actually changed, the repositories/branches/commits involved, test results, decisions made, outstanding issues, and the next recommended action.


## Launch coordination

At session startup, read [LAUNCH_STATUS.md](LAUNCH_STATUS.md), identify the assigned task in [LAUNCH_BACKLOG.md](LAUNCH_BACKLOG.md), and read its dependencies plus [LAUNCH_DECISIONS.md](LAUNCH_DECISIONS.md). Continue to follow all repository-specific mandatory reading and existing safety, privacy, Git, testing, documentation and approval requirements.

Before implementing any task, check existing branches, open PRs, recently merged PRs and relevant implementation documentation for overlapping work. Prefer completing, correcting or verifying existing work. Never independently recreate functionality that already exists without documenting why reuse is unsuitable. If a task is partially implemented, scope the assignment to its remaining acceptance criteria. Do not close, merge, modify or replace an existing PR unless separately authorized.

Verify current remote branch heads and PR status before work. Avoid repeating completed investigations. Use one bounded task per implementation PR. Return verification evidence and proposed backlog status changes; never mark incomplete work DONE. Production actions and merges require explicit owner authorization; Frank merges. Routine launch status updates may be batched by the release coordinator to reduce unnecessary documentation PRs.

## Startup and recovery

From the project hub, start with `./bp status`, `./bp doctor`, and `./bp services` as relevant. Use `./bp context A4` for the supported A4 brief lookup, `./bp check <repo>` for supported checks, and `./bp verify mobile --resume` for resumable native verification. These commands do not replace checking the target branch, relevant PRs, dependencies, or current remote state before publication. See [docs/ENGINEERING_WORKFLOW.md](docs/ENGINEERING_WORKFLOW.md) for the lifecycle and [issue 017](issues/017-agent-startup.md) for scoped recovery details; use the underlying startup script directly only when `bp` lacks a needed option, and state the reason.

Request scoped recovery for the failed operation when available. Continue independent work and required validation while reporting progress. Finish authorized PR delivery or report the exact unresolved dependency, attempted recovery, remaining work and minimum action needed. Preserve other checkouts, running services and user changes.
