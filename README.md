# BeerPassport Project Hub

Central source of truth for the BeerPassport 2.0 relaunch. This repository is documentation only: it holds the product context, the improvement plan, the code audit findings, the roadmap, and the operating instructions any agent or developer needs to work on the project.

## What BeerPassport is

BeerPassport is a social beverage discovery and collection app. Users track beverages they have tried and liked, complete curated collections, earn badges, add friends, and see friends' beverage activity and achievements. Search supports beverage name, brewery/producer, and beverage type.

The original app (around 200 users, a 6,000+ beverage catalog) worked but stalled: the interface felt basic, hosting cost roughly $50/month until the credits ran out, catalog maintenance required manual database inserts, the database lifecycle was coupled to API compute, backend releases occasionally broke older installed mobile apps, and the catalog's data provenance was never audited. The relaunch is a targeted product and operations redesign, not a ground-up rewrite.

## Why this repository exists

Five application repositories (`beer-passport`, `beer-passport-server`, `beer-passport-admin`, `beer-passport-web`, `beerpassport-cloud-functions`) hold the code. The relaunch planning material lived in Google Drive documents. This hub consolidates the plan, the audit, and the verified repository state into one place so that ChatGPT, Claude, Codex, GitHub Copilot, local coding agents, and human developers all start from the same facts. It distinguishes verified facts from audit findings, proposals, and open questions.

## Engineering workflow

Read the [Engineering Workflow and Operations Guide](docs/ENGINEERING_WORKFLOW.md) for the engineering history, repository boundaries, `bp` workflows, safety rules and remaining roadmap.

## Agent startup

Start with the repository-local [`./bp`](docs/cli.md): use `./bp status`, `./bp doctor`, and `./bp services` as relevant. Use `./bp context A4` for its supported brief lookup, `./bp check <repo>`, and `./bp verify mobile --resume` where supported. Follow the [agent execution lifecycle](docs/ENGINEERING_WORKFLOW.md#agent-execution-lifecycle); use direct scripts only for targeted operations `bp` does not support and record why. See [issue 017](issues/017-agent-startup.md) for historical pilot evidence and detailed scoped recovery guidance.

`bp` uses configurable `BP_HUB_ROOT`, `BP_MOBILE_ROOT`, `BP_SERVER_ROOT`, and `BP_ADMIN_ROOT` paths and does not modify global PATH.

## Document map

| File | What it contains |
|---|---|
| [README.md](README.md) | This entry point |
| [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md) | Durable product context: purpose, features worth preserving, goals, constraints, non-goals |
| [CURRENT_STATE.md](CURRENT_STATE.md) | Historical/operational snapshot; see launch status for active release coordination |
| [Engineering handoff](operations/ENGINEERING_HANDOFF.md) | ChatGPT strategy brief, Codex project routing and [engineering plan](issues/014-engineering-efficiency.md) |
| [ROADMAP.md](ROADMAP.md) | Phased relaunch roadmap consolidating the improvement plan and the code audit |
| [AUDIT.md](AUDIT.md) | Full preservation of the initial code audit findings with severity and verification status |
| [REPOSITORIES.md](REPOSITORIES.md) | Inventory of the five existing repositories: purpose, tech, entry points, commands, gaps |
| [ARCHITECTURE.md](ARCHITECTURE.md) | System architecture as verified in October 2026 (legacy shape; see SYSTEM_OVERVIEW.md for the current production view) |
| [SYSTEM_OVERVIEW.md](SYSTEM_OVERVIEW.md) | Cross-project system overview verified 2026-12-06: production architecture, release paths, AWS state, status matrix |
| [TECHNICAL_DECISIONS.md](TECHNICAL_DECISIONS.md) | Existing technical decisions, with status, rationale, and evidence |
| [LAUNCH_STATUS.md](LAUNCH_STATUS.md) | Current launch state, blockers, handoffs and next action |
| [LAUNCH_BACKLOG.md](LAUNCH_BACKLOG.md) | Dependency-aware release task ledger |
| [LAUNCH_DECISIONS.md](LAUNCH_DECISIONS.md) | Owner-accepted launch decisions |
| [Heritage 2.0 implementation plan](product/redesign/Heritage_2.0_Implementation_Plan.md) | Authoritative approved requirements, screen matrix, D1-D8/A4-A5 execution and dependencies |
| [product/redesign/](product/redesign/README.md) | Heritage product evidence and linked technical specifications; historical documents are identified |
| [AGENTS.md](AGENTS.md) | Instructions every AI coding agent must follow when working on BeerPassport |
| [decisions/](decisions/) | Durable per-decision records |
| [research/](research/) | External research with sources, dates, and licensing notes |
| [issues/](issues/) | Implementation briefs for substantial cross-repo tasks |
| [templates/](templates/) | Task and session-handoff templates |

## How to begin

1. If you are an AI coding agent, read [AGENTS.md](AGENTS.md) first and follow it exactly.
2. Read [LAUNCH_STATUS.md](LAUNCH_STATUS.md), then the assigned [LAUNCH_BACKLOG.md](LAUNCH_BACKLOG.md) task and [LAUNCH_DECISIONS.md](LAUNCH_DECISIONS.md).
3. Read [PROJECT_CONTEXT.md](PROJECT_CONTEXT.md), [CURRENT_STATE.md](CURRENT_STATE.md), and [ROADMAP.md](ROADMAP.md) as applicable.
4. Consult [REPOSITORIES.md](REPOSITORIES.md) and [ARCHITECTURE.md](ARCHITECTURE.md) for the repositories your task touches.
5. Check [TECHNICAL_DECISIONS.md](TECHNICAL_DECISIONS.md) and the [decisions/](decisions/) folder before proposing architectural changes.
6. Use the templates in [templates/](templates/) for new tasks and session handoffs.

## Source material

This hub was built from two primary sources, preserved unchanged in Google Drive (`Jarvis/BeerPassport`):

- `BeerPassport_2_0_Product_and_Engineering_Plan.docx` (October 2026): the relaunch and engineering plan.
- `BeerPassport_Initial_Code_Audit_Problems_Found.docx` (October 9, 2026): the initial code audit of the five repositories.

Verified against the five GitHub repositories under `FrankPizz10` in October 2026. Where the documents and the repositories disagree, the discrepancy is documented rather than silently resolved.


## Mobile development and release restoration

See [Expo/EAS recovery plan](operations/EXPO_EAS_RECOVERY_PLAN.md) for the proposed workstation, environment, build, Maestro, store-release and OTA recovery sequence. Implementation is tracked in [issue 013](issues/013-expo-eas-restoration.md).
