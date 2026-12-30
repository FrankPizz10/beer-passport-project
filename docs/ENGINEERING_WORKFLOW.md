# BeerPassport Engineering Workflow and Operations

This guide is the human onboarding and workflow map for BeerPassport engineering. For exact CLI behavior, `docs/cli.md` is authoritative. Read only the relevant sections for a task; use the linked plans for detailed acceptance criteria.

## Engineering history

Before the engineering efficiency audit, work relied on repeated repository discovery, long instruction/context reads, manual diagnosis of local setup, and conversation-by-conversation recovery. The audit found recurring friction around Metro ownership and compatibility, simulator startup, native rebuild decisions, normal versus test authentication, permission denials, checkout/PR discovery, and repeated verification. These findings describe inspected checkouts, not measured production incidence. No telemetry baseline or measured time/token savings was available.

| Milestone | Status | Purpose and implementation | PR | Evidence boundary |
|---|---|---|---|---|
| A1 | Merged | Read-only iOS doctor for checkout, runtime, dependencies, services, Metro and simulator readiness | Mobile #92 | Implemented; efficiency gains anticipated, not quantified |
| A2 | Merged | Guarded Metro reuse across compatible mobile launcher sessions | [Mobile #93](https://github.com/FrankPizz10/beer-passport/pull/93) | Launcher reuse safeguards merged; actual normal and seeded simulator flows and cached native build reuse remain unverified |
| A3 | Merged | Resumable native verification and saved progress | [Mobile #94](https://github.com/FrankPizz10/beer-passport/pull/94) | Verifier and scripted Home/Category scenarios merged; evidence covers those scenarios, not every device or release path |
| A3.1 | Approved/pilot | Startup recovery and bounded evidence workflow | Hub issue 017 | Pilot evidence recorded; not a universal capability guarantee |
| A3.2 | Merged | Repository-local `bp` CLI for status, diagnostics, checks and native verification | [Hub #49](https://github.com/FrankPizz10/beer-passport-project/pull/49) | CLI functionality and automated checks merged; live cross-repository service and simulator workflows are not established by these checks |
| A3.3 | Merged | `bp up`/`down --owned` lifecycle management for shared, mobile and admin services | [Hub #50](https://github.com/FrankPizz10/beer-passport-project/pull/50) | Ownership guards, reservation and isolated Docker lifecycle coverage merged; existing-service, authenticated mobile, simulator and admin workflows remain unverified |
| A4 | Approved | API contract tests and incremental OpenAPI adoption | Hub issue 015 | Planned; not complete |
| A5 | Approved | Prisma and coordinated release improvements | Hub issue 016 | Planned; not complete |

Merged functionality includes A1–A3.3; the A3.1 startup procedure has pilot evidence. These statuses establish merged code and its reported scoped checks, not successful live use across every repository, simulator, account mode, or existing service. Reduced retries, startup time, rebuilds, or AI consumption are anticipated outcomes; measure them against BP-106E before claiming gains.

## Architecture and repository layout

For Heritage 2.0 implementation, the active order is the [authoritative Heritage plan](../product/redesign/Heritage_2.0_Implementation_Plan.md): D1-D8, then A4/A5. Managed artwork is a public relaunch requirement. Earlier Heritage work packets and the old `BP-106*` / `BP-201–203` rows are historical context or mapped work; they do not define a competing sequence.

The four primary repositories are mobile `beer-passport` (Expo/React Native client), server `beer-passport-server` (Express API, Prisma migrations and local shared services), admin `beer-passport-admin` (admin web/API and privileged workflows), and this project hub `beer-passport-project` (decisions, plans, launch coordination and tooling). Web and cloud-functions repositories remain part of the wider product but are outside the four-repository engineering workflow.

Default sibling paths are `ProjectHub/beer-passport-project`, `Frontend/beer-passport`, `Backend/beer-passport-server`, and `Admin/beer-passport-admin`; the hub command resolves its own checkout and sibling paths. Set `BP_HUB_ROOT`, `BP_MOBILE_ROOT`, `BP_SERVER_ROOT`, or `BP_ADMIN_ROOT` to override. `bp` validates each configured repository's local Git origin, then delegates to scripts owned by that repository. It is a standard-library Python wrapper, not a replacement implementation.

```mermaid
flowchart LR
  H[Project hub: plans, decisions, bp] --> M[Mobile: Expo app]
  H --> S[Server: API, Prisma, local shared services]
  H --> A[Admin: web/API, privileged workflows]
  M --> S
  A --> S
```

## Command reference

`docs/cli.md` is the complete exact syntax reference and documents exit codes, side effects and ownership guards. Commands run from the hub checkout unless stated otherwise.

| Command | Directory / runner | Purpose and prerequisites | Result, failure and safety |
|---|---|---|---|
| `./bp status` | Hub; either | Local checkout, lease records and bounded service diagnostics; Python/Git/Docker | Read-only, no network. Lease records are not proof of live ownership. Nonzero on invalid checkout/probe. |
| `./bp doctor` | Hub; either | Local diagnostics for hub/mobile/server/admin; all configured checkouts | Read-only; unknown or invalid checkout is reported, no repairs. |
| `./bp doctor mobile` | Hub; either | Mobile iOS doctor; compatible mobile checkout and npm | Read-only. Failure indicates unsafe/unknown reuse. |
| `./bp services` | Hub; either | Bounded TCP listener checks; none | `busy` proves listener only, not service identity/health. Read-only. |
| `./bp context A4` | Hub; either | Locate approved API contract brief | Prints path; missing brief exits nonzero. |
| `./bp check mobile` | Hub; Codex or Frank | Lint, format, typecheck, tests; mobile dependencies | Stops on first failure; local suite is not all CI. |
| `./bp check server` | Hub; Codex or Frank | Lint, tests, build; server dependencies | Does not run CI database release/integration checks. |
| `./bp check admin` | Hub; Codex or Frank | Lint, format, tests, build; admin dependencies | Stops on first failure; CI has additional gates. |
| `./bp verify mobile [--resume]` | Hub; usually Frank for device observation, Codex for scripted run | A3 native verifier; mobile setup and simulator as required | Resumes saved progress when requested; does not imply release readiness. |
| `./bp up shared` | Hub; Frank or authorized Codex | Starts server Compose stack; Docker and server checkout | May migrate/seed local DB. Never production. Borrowed/incompatible services preserved. |
| `./bp up mobile [--synthetic-auth]` | Hub; Frank for manual use, Codex for authorized verification | Starts repository mobile launcher; simulator and dependencies | Normal auth is default. Synthetic cohort is explicit test mode. May boot/build/start documented local dependencies. |
| `./bp up admin` | Hub; Frank or Codex | Admin dev launcher; existing Postgres/Auth listeners | Starts admin web/API; requires validated local services. |
| `./bp down --owned [shared|mobile|admin|all]` | Hub; only the service starter/owner | Stops recorded owned components after identity and ownership recheck | Borrowed, stale or changed ownership is preserved; shared volumes retained. |

Exact underlying scripts and behavior can change; consult [CLI reference](cli.md), the [mobile repository README](https://github.com/FrankPizz10/beer-passport/blob/release/2.0/README.md), and each repository README/scripts. Mobile scripts include `npm run ios:simulator`, `npm run ios:simulator:test`, `npm run ios:doctor`, and `npm run ios:verify`. Server local Compose and admin `scripts/dev-local.sh` are repository-owned. The `bp` wrapper commands and A3.3 implementation are merged. Automated and isolated integration checks do not verify live use with existing BeerPassport services, authenticated mobile sessions, simulator state, or the admin launcher; treat those workflows as unverified until evidence exists.

## Agent execution lifecycle

Use this sequence for implementation assignments. Keep it as one bounded pass and record evidence as you go.

1. Read applicable hub and repository instructions, the assigned milestone, its dependencies and acceptance criteria. Use the Heritage plan as authority for D1-D8 and A4/A5 work.
2. Check local repository state, target branch, relevant open/recent PRs, remote branch head and dependencies. `bp status` and `bp doctor` provide local workspace evidence; inspect GitHub/remote state separately before publication.
3. Use `./bp` for supported workspace, readiness, verification and check operations. Use direct commands for focused checks or when `bp` has no equivalent, and record the bypass and reason. See [the exact command reference](cli.md).
4. Resolve the target repository's pinned runtime once with `./bp runtime <repo>`, then use `./bp exec <repo> -- <command>` for commands that require it; see the CLI reference for pin and discovery limitations. For mobile, select Node 24 from `.nvmrc` and confirm npm 10 from `packageManager`/`engines`; do not repeatedly re-diagnose the toolchain.
5. Read current state and relevant source first. Consult historical plans, full logs and dependency internals only when needed; use targeted searches and bounded diagnostics, and reuse verified facts.
6. Turn the criteria into a bounded checklist with an explicit completion condition.
7. Implement only the assigned scope. Run focused checks while iterating, investigate baseline failures early, and distinguish them from introduced regressions. Preserve required compatibility, security and product acceptance criteria.
8. Before first PR publication, complete applicable broader checks and required native verification. For mobile, native UI verification defaults to iOS and uses the existing simulator workflow, test accounts, dependency preflight, service reuse and resumable verifier. Preserve lockfiles. Keep Android code compatible, cover Android Back in automated tests where practical, and retain applicable Android CI checks. Android native testing is out of scope.
9. Batch completed changes into a small number of pushes. Monitor CI for state changes and investigate failures; avoid repeated polling when no new evidence is available.
10. Review the final diff, report checks and evidence, risks, remaining conflicts and next action. Stop when the assigned deliverable and required verification are complete. The orchestrator reconciles the launch backlog and summary after Frank merges, before dispatching dependent work; see [launch handoff rules](../LAUNCH_STATUS.md#agent-handoff-rules). Agents check merged PR evidence when task status disagrees with the assignment.

### `/goal` and handoff

Use `/goal` for substantial implementation with meaningful dependencies or persistence. Use a normal prompt for documentation, review and small changes. Every goal needs bounded acceptance criteria and an explicit completion condition. After interruption, resume from the branch, checklist, durable notes and last evidence; do not repeat completed discovery. Do not add work after the deliverable and its verification satisfy the assignment.

Implementation handoff reports should include repository/branch/PR/commit, changed files, exact checks and results (including anything not run), evidence links, decisions and risks, unresolved instruction conflicts, and one next action. Use the [session handoff template](../templates/session-handoff-template.md) when ending an implementation session. Preserve Frank's merge, release and product authority and the [Safe Git and feature-branch rules](../AGENTS.md).

### Mobile verification policy

Use the iPhone 18 Pro Max at standard text size as the primary native acceptance target. Prioritize Day/Night appearance and functional verification of affected screens. Defer dedicated iPhone 17e, maximum dynamic text size and comprehensive native accessibility testing until the end of the relevant epic or integrated D8 QA. Run compact-device or maximum-text checks earlier only when directly relevant, investigating a concrete regression, or explicitly requested by Frank.

Retain automated accessibility assertions, semantic controls and accessible implementation standards throughout. Android native testing is out of scope. Record deferred checks, their reason and their scheduled epic or D8 milestone in the [Heritage baseline](../product/redesign/Heritage_2.0_Integration_Baseline.md). Deferred checks remain scheduled QA and do not constitute failed implementation requirements.

Reuse compatible native builds, simulators, Metro instances and local services after checking identity, mode, health and ownership. Preserve Frank-owned and other Codex-owned sessions. Avoid redundant Maestro runs, rebuilds and simulator configuration changes. Report launcher, simulator, service or permission blockers immediately in a progress update. Investigate the cause and allow at most one targeted recovery attempt before escalating an unresolved blocker. Continue independent checks when possible.

### Mobile operational details

Follow the [mobile repository instructions](https://github.com/FrankPizz10/beer-passport/blob/release/2.0/AGENTS.md) for implementation and ownership safeguards. The verification policy above supersedes older device and text-size acceptance guidance in mobile documentation. Mobile's startup guidance now follows the hub lifecycle and `bp`. Keep the mobile instructions' simulator launch/reuse and shutdown ownership rules, normal versus synthetic test accounts, dependency preflight and resumable verification intact. If service identity, compatibility or ownership is uncertain, diagnose before reuse or shutdown. Focused tests belong in the implementation loop. Complete one applicable check pass and affected-screen native verification under the policy above before initial PR publication. The supported `bp` command is preferred when it wraps the documented mobile operation.

For native verification, group authenticated test-mode flows together, then group manual authentication and account-switching flows when applicable. Repeat only scenarios affected by later changes. Start with `./bp doctor mobile` and use `./bp verify mobile --resume` for an interrupted compatible run. Use `./bp franksim` for Frank’s release inspection and the separate Codex workflow documented in the [CLI reference](cli.md#franks-ios-simulator) for feature verification. Preserve launcher and verifier ownership, mode, lockfile and recovery checks.

## Practical workflows

Start a session and inspect state without changing services:

```bash
cd /path/to/ProjectHub/beer-passport-project
./bp status
./bp doctor
./bp services
```

For Frank’s release inspection, use `./bp franksim` and `./bp franksim status` as documented in the [CLI reference](cli.md#franks-ios-simulator). For normal authentication in the feature checkout:

```bash
./bp doctor mobile
./bp up mobile
# Exercise the app and sign in with the normal configured account.
```

Implement and verify a mobile feature (run checks from the hub; add device evidence when required):

```bash
./bp status
./bp doctor mobile
./bp check mobile
# Resume a compatible interrupted run when needed.
./bp verify mobile --resume
```

Server development: inspect first, then start the local stack only when authorized and needed; `up shared` may migrate and seed local data. Run `./bp check server` and repository CI-equivalent integration checks before PR. Admin development: confirm shared listeners using `./bp services`, run `./bp up admin`, then `./bp check admin`. Resume an interrupted native run with `./bp verify mobile --resume`. Diagnose an unhealthy environment with `./bp doctor`, `./bp doctor mobile`, and `./bp services`; these are diagnostic only. A3.3 ownership behavior is implemented and has isolated test coverage; its live existing-service, simulator/mobile and admin workflows remain unverified. Follow the CLI reference and verify environment ownership before using `./bp up shared`, `./bp up mobile`, `./bp up admin`, or `./bp down --owned <component>`.

## Agent operating model

Frank owns product, architecture, security, release authorization and PR merges. Codex coordinates bounded implementation, verifies evidence, maintains the branch and PR, and records handoffs. Implementation boundaries: hub owns plans/contracts/coordination; mobile owns app UI/client behavior; server owns API and migrations; admin owns admin projections/workflows. Cross-repository changes use linked, revision-specific PRs and documented merge order.

Continue an existing conversation for the same task, review fixes and routine CI corrections. Start a new one for unrelated work or when a failed strategy has accumulated excessive context; carry branch, acceptance rows and last evidence. Deterministic scripts should replace repeated manual investigation. Follow [engineering handoff](../operations/ENGINEERING_HANDOFF.md) for model selection and escalation policy. Sandbox permission is distinct from task authorization: request narrowly scoped elevation for allowed Git metadata, remote fetch/push or cross-checkout writes; do not bypass denials.

## Safety and limitations

Normal authentication uses the configured real development identity and preserves authorization. Synthetic authentication is explicitly selected test cohort behavior and must not be treated as production identity or authorization evidence. Local shared startup can run migrations and fixture/catalog seeding; inspect its repository script and data effects first. Borrowed services are not owned and must not be stopped. Docker volumes are preserved by owned shutdown. Metro reuse requires compatible checkout/mode; a listener alone is not proof. Native verification covers only its scripted scenarios. Local checks are not CI, and CI is not production readiness. Production gates remain governed by the launch ledger.

## Remaining roadmap

- **A3.3 merged:** CLI service lifecycle ownership implementation and isolated automated integration are complete; live simulator/mobile/admin and existing-service workflows remain unverified.
- **A4:** API contract improvements per [issue 015](../issues/015-api-contracts.md).
- **A5:** Prisma/release coordination per [issue 016](../issues/016-prisma-releases.md).
- **BP-106E:** measure engineering efficiency using the baseline and metrics in [issue 014](../issues/014-engineering-efficiency.md); do not assume savings.
- **Production readiness:** continue launch blockers and evidence in [LAUNCH_STATUS](../LAUNCH_STATUS.md), [backlog](../LAUNCH_BACKLOG.md), and accepted [decisions](../LAUNCH_DECISIONS.md).

## Maintenance convention

When a command, script, or workflow changes, update the owning repository's command documentation and the relevant section of this guide in the same PR. Keep `docs/cli.md` authoritative for syntax and behavior; link to detailed plans instead of copying acceptance criteria.
