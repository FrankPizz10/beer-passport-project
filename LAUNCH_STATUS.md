# BeerPassport Launch Status

Engineering handoff updated 2026-12-20. Other launch evidence is the 2026-12-14 snapshot.
Release target: BeerPassport 2.0
Overall status: PRE-RELEASE — NO-GO

## Current objective

Complete the Heritage redesign and prepare a controlled production relaunch. This page is the agent-session entry point; the backlog is the task ledger and decisions are in [LAUNCH_DECISIONS.md](LAUNCH_DECISIONS.md).

## Active branches

- Hub: `main`
- Mobile: `release/2.0`
- Server: `release/2.0`
- Admin: `master`
- Web: `main`
- Cloud Functions: `master`

## Active milestone

- **M0 — Launch coordination:** BP-000 merged in [hub #45](https://github.com/FrankPizz10/beer-passport-project/pull/45).
- **M1 — Development and production readiness:** open.
- **M2 — Heritage mobile redesign:** in progress through BP-106D. Local development restoration is complete.
- M3 integration/regression, M4 signed build/TestFlight and M5 controlled release have not passed their gates. M6 is post-launch.

## Current tasks

- **BP-000:** DONE. Launch management merged in #45.
- **BP-001:** DONE. Mobile PR [#78](https://github.com/FrankPizz10/beer-passport/pull/78) merged to `release/2.0` at `99a5f1da8b8f1debe1712685f677da7fd6a19ce1`. Frank confirms the iOS simulator is running, local Docker services work, and the development database is seeded. These are owner-confirmed observations, not independent test claims.
- **BP-002:** READY for read-only production deployment/migration evidence reconciliation.
- **BP-003:** PARTIALLY VERIFIED. Frank confirms Firebase setup and standing, active Apple Developer membership, and that the existing Expo project is accessible. Credential, entitlement, account-access, EAS environment/configuration, signing and remote-counter checks remain.
- **BP-004:** READY for source configuration work. Existing mobile PR #58 addresses only the Xcode image pin; see PR reconciliation below.
- Mobile [#92](https://github.com/FrankPizz10/beer-passport/pull/92) merged A1 after BP-106D. A2 merged in [#93](https://github.com/FrankPizz10/beer-passport/pull/93). BP-106E is the next feature. Earlier Heritage rows are historical.
- Approved and pending implementation — [A4 — API contracts](issues/015-api-contracts.md) and [A5 — Prisma and coordinated releases](issues/016-prisma-releases.md).

## Release blockers

- The deployed API revision and full production migration state are not established by the [iOS release runbook](operations/IOS_APP_STORE_RELEASE_RUNBOOK.md).
- The existing Expo project is accessible per Frank; EAS environment/configuration, worker build settings, signing, remote counters and non-production API/Firebase isolation still need verification. Current iOS marketing version/build are owner-confirmed as 1.0.12 (17); no V2 version is selected.
- Firebase billing standing, Apple App Store Connect access/record/signing details, and applicable service credentials/entitlements still need their documented checks. Membership alone does not establish signing readiness.
- Backup/restore feasibility against the accepted 24-hour RPO and 4-hour RTO has not been demonstrated. Existing backup PR #46 says 15 minutes; reconcile that statement with DEC-005 before treating it as the target.
- Installed-client compatibility, privacy/data-integrity gates, live link checks, native regression, signed candidate, TestFlight and store package remain open.
- No production deployment, database continuity verification, backup restoration, signed candidate or TestFlight validation is claimed here.

## Open pull requests requiring attention

Targeted reconciliation on 2026-12-14 covered open PRs across the hub and five application repositories. CI states below are current check-run results for each PR head; “no checks” means GitHub reported zero check runs.

| Repository / PR | BP task | Current status and CI | Remaining acceptance criteria | Recommended disposition |
|---|---|---|---|---|
| [Hub #44](https://github.com/FrankPizz10/beer-passport-project/pull/44) | BP-101, BP-107 | Open; no CI checks | Owner approval of Discover reference screen; open Day/Night and prototype evidence gaps in PR remain | Continue review; use its code-first/reuse inventory and do not repeat its audit |
| [Hub #38](https://github.com/FrankPizz10/beer-passport-project/pull/38) | BP-103–BP-107 | Open; no CI checks | Six post-edit visual recaptures, Favorites Return-label check, grayscale parity, Night treatment, native/backend and accessibility/device evidence remain per PR | Continue review; reuse its matrix and close only remaining criteria |
| [Mobile #58](https://github.com/FrankPizz10/beer-passport/pull/58) | BP-004 | Open; 5/5 checks passed | Xcode 26.2 pin is only a slice; EAS file/config, Node 24.22.1, isolation, signing and remote-counter checks remain | Continue review; verify against runbook before any follow-up implementation |
| [Server #82](https://github.com/FrankPizz10/beer-passport-server/pull/82) | BP-201 | Open; migration rehearsal passed, build-and-test failed, change classification passed | Resolve failed CI and complete review; this is a foundation only, not dynamic artwork launch scope | Continue existing PR after CI repair; keep post-launch and outside launch critical path |
| [Admin #71](https://github.com/FrankPizz10/beer-passport-admin/pull/71) | BP-201 | Open; API build and vulnerability scan failed; client checks skipped; deployment skipped | Resolve linked schema/CI issue after server #82 is ready; preserve server-first merge order | Continue as coordinated mirror after server PR; no duplicate schema work |
| [Admin #46](https://github.com/FrankPizz10/beer-passport-admin/pull/46) | BP-006 | Open; API checks and vulnerability scan passed; deployment skipped | Align its 15-minute RPO language with accepted 24-hour RPO, then prove restore and timed 4-hour RTO; no operations have run | Continue review after owner review of the target discrepancy; do not deploy/activate from this PR |

No existing PR was modified, closed, replaced or merged for this assignment. Check results are not evidence of deployment.

## Recently completed

- **BP-001 — local development restoration:** mobile PR [#78](https://github.com/FrankPizz10/beer-passport/pull/78) merged 2026-12-14. Earlier simulator cache/package repairs are in merged PRs [#76](https://github.com/FrankPizz10/beer-passport/pull/76) and [#77](https://github.com/FrankPizz10/beer-passport/pull/77). Owner confirmation covers local readiness; comprehensive native regression stays under BP-013.

## Pending decisions

- The five launch decisions DEC-001–DEC-005 were accepted by Frank on 2026-12-14 and are recorded in [LAUNCH_DECISIONS.md](LAUNCH_DECISIONS.md).
- Frank must approve the Discover reference screen before broad redesign propagation. This is a visual approval gate, not a reopening of the accepted launch decisions.
- Current marketing version/build and EAS remote counters are separate facts; Frank chooses the V2 public version when the release process reaches that gate.

## Next recommended action

Mobile [#94](https://github.com/FrankPizz10/beer-passport/pull/94) merged A3. Review the [A3.1 startup procedure and pilot](issues/017-agent-startup.md). Start read-only A5.1 with BP-002 independently. Sequence A4 catalog work after A3.1. Preserve existing launch gates.

## Agent handoff rules

- Read [AGENTS.md](AGENTS.md), this status page, the assigned backlog task, its dependencies and relevant accepted decisions.
- Before implementation, reconcile overlapping branches, open/recently merged PRs and implementation documentation; prefer finishing or verifying existing work.
- Follow repository-specific instructions, use one bounded task per implementation PR, and report verification evidence plus proposed status changes.
- Record owner-confirmed observations as such; never claim tests, deployment or completion without evidence. Never mark incomplete acceptance criteria DONE.
- Do not deploy, modify production, merge PRs or take other gated release actions without Frank's explicit authorization. Frank merges.
- Batch routine status edits with the release coordinator's next documentation change where practical.

## References

- [Launch backlog](LAUNCH_BACKLOG.md) · [Launch decisions](LAUNCH_DECISIONS.md)
- [iOS App Store release runbook](operations/IOS_APP_STORE_RELEASE_RUNBOOK.md)
- [Expo/EAS recovery plan](operations/EXPO_EAS_RECOVERY_PLAN.md)
- [Heritage audit and implementation matrix](product/redesign/Heritage_Prototype_Audit_and_Spec.md)
- [Code-first transition review (open PR #44)](https://github.com/FrankPizz10/beer-passport-project/pull/44)
- [System overview](SYSTEM_OVERVIEW.md)

## Milestones

M0 — Launch coordination · M1 — Development and production readiness · M2 — Heritage mobile redesign · M3 — Integration and regression testing · M4 — Signed build and TestFlight · M5 — Controlled production release · M6 — Post-launch improvements
