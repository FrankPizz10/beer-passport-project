# A3.1 — Reliable agent startup and permission diagnostics

**Historical pilot guidance.** The procedure and command examples below document the A3.1 startup/recovery pilot. For current task execution, follow the concise [agent lifecycle](../docs/ENGINEERING_WORKFLOW.md#agent-execution-lifecycle) and prefer `./bp` where it supports the operation. The recovery details here remain applicable when a specific probe or Git operation fails.

Approved 2026-12-20 · After A3, before A4 · [Launch ledger](../LAUNCH_BACKLOG.md)

## Problem and scope

A mobile session stopped when Git could not write FETCH_HEAD. It later read the local plan but stopped again when GitHub DNS failed. A separate scoped read-only check confirmed matching local and remote heads. The two failures involve different capabilities. A successful check in one session does not grant access in another.

Use this procedure immediately. After A3, pilot it in a fresh mobile task and propose concise repository instruction changes for review. Keep global rules and sandbox settings unchanged.

## Startup procedure

1. Read applicable rules and the assigned task. Under the BeerPassport workspace the hub is ProjectHub/beer-passport-project, mobile Frontend/beer-passport, server Backend/beer-passport-server and admin Admin/beer-passport-admin. Verify each root with `git rev-parse --show-toplevel`. Use the hub's LAUNCH_STATUS.md, assigned LAUNCH_BACKLOG.md rows, LAUNCH_DECISIONS.md and linked brief. If the workspace differs, use the authorized GitHub connector for the named file at a verified revision.
2. Run `git --no-optional-locks status -sb` and `git rev-parse HEAD`. Compare with `git ls-remote origin refs/heads/release/2.0` for mobile/server, main for hub and master for admin. Check relevant branches, open PRs and recent merges separately via GitHub MCP or gh. A successful Git status does not establish upstream freshness. Check each command's result independently.
3. If DNS or sandbox access fails, request narrowly scoped escalation through the session's command tool when available. For remote reads use a connected GitHub tool if available. If both are unavailable, use recent coordinator evidence with revision and source recorded. Do not claim independent verification. Continue local work that does not depend on missing evidence.
4. When verified revisions match and the commit exists locally, skip fetch. Create or select the approved isolated feature branch locally after checking user changes and existing work. Branch creation needs writable Git metadata, not network access. If the local branch already exists, inspect it before switching. If Git denies a write, request scoped permission for that operation only. Never edit protected branches or bypass a denial.
5. If upstream advanced, fetch only the required ref with authorized access and reconcile before integration. Recheck upstream and PR overlap before publishing. If publishing is blocked, preserve local commits and report the exact pending step. Never repeat a failed command unchanged or expose tokens, full environment values or raw logs.

## Acceptance and handoff

- Exercise matching and stale refs, unavailable DNS, denied Git metadata, missing connector, unavailable escalation and existing feature branch using fixtures or recorded evidence. No live permission changes.
- Distinguish local checks, coordinator evidence and fresh remote evidence. Report one short outcome per failed capability with fallback, remaining work and the minimum action needed. Preserve running simulators and other checkouts.
- Compare startup calls, repeated reads, continuations and manual interventions against the A3 incident. Do not claim savings without measurements.
- Start with Luna Medium in the hub. Reuse this brief from repository-specific instructions after approval. Add a diagnostic script only if repeated work remains. No new integrations, paid tooling or broader access required.

## Working command and pilot — 2026-12-20

From the project hub, use Python 3.9+ and Git. The remote inventory also uses GitHub CLI.

```bash
python3 scripts/startup.py mobile --feature codex/a3-native-verification
python3 scripts/startup.py server --local
python3 -B scripts/test_startup.py
```

Choose hub, mobile, server or admin. Supply --root for a different checkout. --feature checks the named local branch. Default mode checks the expected remote base and samples up to 20 open and five merged PR numbers. Inspect relevant PRs and remote branches separately for overlap. Output is local diagnostic evidence. Exit 0 means requested probes completed, 1 means incomplete remote evidence, 2 means invalid checkout or usage. A dirty checkout or differing head still needs review. A missing local branch says nothing about remote branches. Never use the exit code as permission to write.

**Recovery drill.** The original A3 session stopped on FETCH_HEAD denial and again after DNS failure. The coordinator verified the head independently and the mobile session later switched branches through scoped Git escalation. In the pilot, one local-only invocation confirmed the existing branch. A default invocation reported DNS and GitHub network failures while retaining local evidence. A scoped retry confirmed release/2.0 at dd61300, local feature at e0c83e2, no open mobile PRs and #94 merged. No fetch, branch switch, simulator interaction or user continuation was needed for this pilot. Historical call totals, repeated reads and token savings are unknown.

| Scenario | Required outcome |
|---|---|
| No CLI, connector or escalation available | Retain local checks, cite any coordinator revision with source and age, mark remote unknown, continue independent checks. Defer publication until verified. |
| Metadata write denied and escalation unavailable | Preserve the current branch, avoid source edits on protected branches, finish read-only review and report the exact blocked operation. |
| Existing branch or changed head | Inspect changes, ancestry and PR overlap. Do not assume a stale checkout, reset, overwrite or create duplicate work. |
| Failure after partial implementation | Record failed assertion, changed strategy, completed and remaining rows. Continue every independent row before yielding. |

## Approved repository guidance

> Run the hub startup inventory for this project, or equivalent checks if unavailable. Follow issue 017 for scoped recovery. Report progress while continuing authorized work. A failed probe blocks only dependent steps. Finish required validation and PR delivery or identify the concrete unresolved dependency, attempted recovery and smallest missing action. Never treat uncertainty as success.

Frank approved adoption across the four repositories. Each change takes effect when its PR merges. In a fresh session provide the issue link or local path with the assignment.

## Model and handoff strategy

Use scripts for deterministic checks and Luna Medium for bounded edits with clear tests. For native verification start with Terra Medium. A3 finished after a change of model and session, so causality remains unknown. After a repeated avoidable stop, hand off the existing branch, acceptance rows, last failing evidence and next command to a fresh capable session. Keep the same thread for routine CI fixes. Track continuations, repeated reads, tool failures, user prompts and available usage per completed task using issue 014 §G.
