# A3.3 Service Management Handoff

## Objective worked on

Extend the project hub `bp` incrementally for shared services, mobile, explicit authenticated simulator test mode, admin development, diagnostics and owned shutdown.

## Changes actually made

- Added `up shared|mobile|admin`, `up mobile --synthetic-auth`, `doctor`, ownership status and `down --owned` adapters.
- Added restrictive local leases under ignored `.git/bp-runs`, checkout/process identity rechecks, and Compose `stop` without volume removal.
- Documented commands and connected CLI changes to the hub startup CI workflow's path filter.

## Repositories, branches, and commits involved

- Hub repository, branch `codex/a33-service-management`.
- Commits: `65789e30458bec5021ac4b4d956b096af13bb3f0` and `063d4d38d1c4caedb032f178219bb94d9279dc30`.
- PR [#50](https://github.com/FrankPizz10/beer-passport-project/pull/50), open against `main`; not merged.

## Tests and results

- `python3 -B scripts/test_startup.py`: 5 passed locally.
- `python3 -B scripts/test_bp_cli.py`: 16 passed locally.
- Python compile check and `git diff --check`: passed locally.
- GitHub has not reported a workflow run/status for the latest PR commit yet.

## Decisions made

- Reuse the existing mobile `ios:simulator` launcher in normal auth mode; synthetic test mode requires an explicit flag.
- `up shared` uses the existing local Compose configuration, which applies local Prisma migrations and additively seeds missing local catalog rows. Shutdown uses `stop`, retaining volumes.
- An unowned busy listener is borrowed and preserved. The PR does not mark any work complete in the launch backlog.

## Outstanding issues and risks

- This machine has no sibling mobile, server or admin checkout. Real cold/warm service, auth, admin and simulator flows remain unverified.
- GitHub has not returned CI evidence for the PR commit. Recheck PR #50 checks.
- No services, simulator state, volumes or production resources were changed.

## Next recommended action

Recheck PR #50 CI and, when the sibling checkouts are available in an isolated local setup, run the requested cold/warm, conflict, ownership, interruption and shutdown integration flows before owner review.
