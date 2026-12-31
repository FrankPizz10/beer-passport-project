# BP CLI provenance and recovery handoff

## Objective worked on

Record local backend image provenance and provide conservative Auth and stale
record recovery guidance.

## Changes actually made

The hub adds image inspection, Auth recovery plans with interactive approval,
protected live exports, and approved archival of records after absence checks.
The server supplies local build labels and an input fingerprint helper.

## Repositories, branches, and commits involved

Hub branch `codex/bp-provenance-recovery` depends on
[server PR #96](https://github.com/FrankPizz10/beer-passport-server/pull/96)
at `a77ddde5431cb35a52cfa4fb25164a2df3da1ed3`.

## Tests and results

The Python CLI suite ran 149 tests with two opt-in integration tests skipped.
The isolated Firebase test separately passed three starts and clean exports.
The server provenance Node test, Jest suite (173 passed, 42 skipped), and
TypeScript build passed locally after Prisma generation. Full server lint
reported 18 errors in unchanged TypeScript files. Docker integration and live
Auth recovery were not run. Both repositories passed `git diff --check`.

## Decisions made

Recovery requires a verified local controller, no known active borrowers and a
verified live export. Untracked images remain intact. Archived records and
backups remain in private Git metadata directories.

## Outstanding issues and risks

A separate working export is updated on clean Auth exit after recovery.
Live recovery remains unverified on a shared emulator. An isolated Firebase
demo project verified export-on-exit and reimport. The hub now retains pending
recovery state until the replacement manager and listeners are verified.
Archival requires recorded process and configuration evidence.
[Server CI](https://github.com/FrankPizz10/beer-passport-server/actions/runs/52921649063) passed. Frank's review remains pending.

## Next recommended action

Review the server PR first, then the dependent hub PR. Frank owns merges.

### Review follow-up

Hub main advanced through documentation-only PR #69. Its changes do not overlap
the CLI files, so the feature branch preserves them without a rebase. Server
release/2.0 is unchanged. The configured server checkout and release branch
lack the helper until server PR #96 is merged and that checkout is updated.
The approved backend PR is unchanged.

Hub main subsequently advanced through PR #70. The feature branch incorporates
both updates and retains the shared Python bytecode rules from main. The only
conflict was in `.gitignore`. The merge preserves the feature branch history.
