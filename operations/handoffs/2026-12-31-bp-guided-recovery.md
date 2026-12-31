# Session handoff

## Objective worked on

Complete guarded local BP recovery and make the normal CLI explain the next safe action. Frank retains merge and production decisions.

## Changes actually made

The hub now checks Git worktree registration, revision ancestry, canonical path and inode when a filesystem device ID changes. Legacy Auth and Frank records can be archived after controller, socket, process, listener and applicable device checks. The guided reset orders borrower reconciliation before Auth, preserves shared records and volumes, and offers an interactive launch using a verified existing stack. It refuses to build shared services. The normal simulator view distinguishes recorded state from verified controller and device evidence.

Legacy PostgreSQL reuse now compares the running container's Compose configuration hash with the resolved local definition. Port, volume, project and health checks remain in place. A mismatch requires owner coordination. Reuse grants no shutdown rights. The CLI reference documents the workflow and its limits.

## Repositories, branches, and commits involved

Hub branch `fix/bp-guided-recovery`, based on integration head `07921e8`. The PR contains the implementation and tests. The primary hub checkout and its untracked handoff remain intact. Backend artwork changes, other checkouts and active services were preserved.

Hub PRs #68 and #73 and backend #96 were confirmed merged. Remote integration heads were checked for all four repositories before implementation.

## Tests and results

- `python3 -B -m unittest discover -s scripts -p 'test_bp*.py'` passed 148 tests with two opt-in tests skipped.
- `python3 -B scripts/test_franksim.py` passed 12 tests.
- `python3 -B scripts/test_startup.py` passed 5 tests.
- The opt-in Docker fixture passed with unique projects, ports and disposable volumes. It verified borrowing, owned stop and restart of the exact containers.
- The opt-in Firebase fixture passed with a temporary HOME, unique demo project and ports. It archived a synthetic stale Auth record, then imported and cleanly restarted the real isolated export twice with the test account preserved. Host process and borrower evidence was simulated for the archive step.
- `git diff --check` passed.

All six requested commands exited 0 in the feature worktree. The original hub was inspected read-only before implementation. The updated feature worktree sees the original hub's records through the registered worktree selector.

## Decisions made

A remount alone cannot prove checkout continuity. A matching inode and independent Git registration and history are required. Legacy records have no historical child process evidence, so the plan also checks current process and listener evidence and explains the limits. Unknown processes are never signalled.

The live PostgreSQL and API containers are healthy for reuse. PostgreSQL's effective Compose hash matches the local definition despite the different file path. The separately recorded Frank Compose project has stopped containers and its volume remains protected. The running API image has untracked provenance.

## Outstanding issues and risks

No live archive, shared restart, Auth restart or simulator launch was performed. Other devices were booted and preserved. The recorded Frank device was shut down and the recorded controller had exited. Legacy process checks cannot identify every detached process. A future launch still checks release compatibility and sign-in. The saved Auth export was present.

Observed plan excerpts

    Ready for approval · archive franksim ... · legacy Git and absence evidence verified
    Hold auth ... · A recorded franksim borrower must be reconciled first
    Healthy stack and API endpoint verified. ./bp up shared can borrow it without rebuilding.

The redirected simulator status reported `state: exited` and `recorded_state: running`.

## Next recommended action

Review and merge the PR. From the updated primary hub, run `./bp fix reset --plan` and then `./bp fix reset` in a terminal. Approve eligible archives in order and review the launch prompt. The plan rechecks evidence after each approval. If evidence changes or a controller remains active, preserve it and follow the reported blocker.
