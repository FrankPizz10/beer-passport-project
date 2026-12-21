# A3.3 Service Management Handoff

## Objective worked on

Extend the project hub `bp` incrementally for shared services, mobile, explicit authenticated simulator test mode, admin development, diagnostics and owned shutdown.

## Changes actually made

- Added `up shared|mobile|admin`, `up mobile --synthetic-auth`, `doctor`, additive `services` diagnostics, ownership status and `down --owned` adapters.
- Added restrictive leases, kernel-backed startup/manager locks, checkout identity checks, and exact Compose project/container ID checks. Shared shutdown targets only verified container IDs and retains volumes.
- Mobile/admin shutdown requests are accepted only while the recorded manager holds its kernel guard. Its live `Popen` handle verifies the fresh process group before signalling. A stale or reused PID without the guard is never signalled.
- Documented commands and connected CLI changes to the hub startup CI workflow's path filter.

## Repositories, branches, and commits involved

- Hub repository, branch `codex/a33-service-management`.
- Original implementation commits: `65789e30458bec5021ac4b4d956b096af13bb3f0` and `063d4d38d1c4caedb032f178219bb94d9279dc30`.
- Review correction commit: `49a136390e7bf6bb6ded6670f1ff3d3f8d55cec4`.
- PR [#50](https://github.com/FrankPizz10/beer-passport-project/pull/50), open against `main`; not merged.

## Tests and results

- `python3 -B scripts/test_startup.py`: 5 passed locally.
- `python3 -B scripts/test_bp_cli.py`: 33 passed locally.
- `python3 -m unittest discover -s scripts -p 'test_*.py'`: 38 passed locally.
- Python compile check and `git diff --check`: passed locally.
- GitHub workflow run [50729664286](https://github.com/FrankPizz10/beer-passport-project/actions/runs/50729664286) passed on the review correction commit. It ran both hub CLI/startup test scripts.

## Decisions made

- Reuse the existing mobile `ios:simulator` launcher in normal auth mode; synthetic test mode requires an explicit flag.
- `up shared` uses the existing local Compose configuration, which applies local Prisma migrations and additively seeds missing local catalog rows. Shutdown uses `stop`, retaining volumes.
- An unowned busy listener is borrowed and preserved. The PR does not mark any work complete in the launch backlog.

## Outstanding issues and risks

- This machine has no sibling mobile, server or admin checkout. Real cold/warm service, auth, admin and simulator flows remain unverified.
- This workstation has no sibling mobile/server/admin checkout. The live cold/warm, simulator, authentication, admin and shutdown flows remain unverified.
- No services, simulator state, volumes or production resources were changed.

## Next recommended action

When sibling checkouts are available in an isolated local setup, run the requested cold/warm, simulator/authentication, admin, interruption and shutdown integration flows before owner review.
