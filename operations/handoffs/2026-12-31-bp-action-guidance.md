# Session handoff — bp action guidance

## Objective worked on
Clarify simulator readiness and provide diagnostics and approved force shutdown.

## Changes actually made
Separated Auth readiness from stale controller ownership, added action explanations and read-only `bp fix` plans. Added an interactive, revalidated force plan for this hub's verified shared containers.

## Repositories, branches, and commits involved
Hub branch `codex/bp-action-guidance`. The review PR contains the implementation commit.

## Tests and results
Local Python CLI suite passed, 121 tests with one opt-in Docker integration test skipped. `git diff --check` passed. Read-only live Frank status and repair plans were checked. Force execution was tested with mocks only.

## Decisions made
Force shutdown supports shared containers only and requires an interactive plan confirmation. Automatic lease repair remains unsupported.

## Outstanding issues and risks
Local stale records remain preserved. No live shutdown was performed. App sign-in and remote branch freshness remain unchecked.

## Next recommended action
Review the PR and the force-shutdown safeguards before merging.
