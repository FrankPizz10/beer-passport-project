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

The Python CLI suite passed 139 tests with one opt-in Docker test skipped.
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
Live recovery remains unverified on a real emulator.
[Server CI](https://github.com/FrankPizz10/beer-passport-server/actions/runs/52921649063) passed. Frank's review remains pending.

## Next recommended action

Review the server PR first, then the dependent hub PR. Frank owns merges.
