# BeerPassport Launch Status

Engineering/design handoff updated 2026-12-23. Other launch evidence is dated in its linked records.
Release target: BeerPassport 2.0
Overall status: PRE-RELEASE — NO-GO

## Current objective

Complete the Heritage redesign and prepare a controlled production relaunch. This page summarizes the task ledger and links to the implementation plan. [LAUNCH_BACKLOG.md](LAUNCH_BACKLOG.md) owns task status; decisions are in [LAUNCH_DECISIONS.md](LAUNCH_DECISIONS.md).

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
- **M2 — Heritage mobile redesign:** in progress under D1-D3 and D8 in the [authoritative Heritage 2.0 plan](product/redesign/Heritage_2.0_Implementation_Plan.md). Local development restoration is complete.
- M3 integration/regression, M4 signed build/TestFlight and M5 controlled release have not passed their gates. M6 is post-launch.

## Current tasks

- **BP-000:** DONE. Launch management merged in #45.
- **BP-001:** DONE. Mobile PR [#78](https://github.com/FrankPizz10/beer-passport/pull/78) merged to `release/2.0` at `99a5f1da8b8f1debe1712685f677da7fd6a19ce1`. Frank confirms the iOS simulator is running, local Docker services work, and the development database is seeded. These are owner-confirmed observations, not independent test claims.
- **BP-002:** READY for read-only production deployment/migration evidence reconciliation.
- **BP-003:** PARTIALLY VERIFIED. Frank confirms Firebase setup and standing, active Apple Developer membership, and that the existing Expo project is accessible. Credential, entitlement, account-access, EAS environment/configuration, signing and remote-counter checks remain.
- **BP-004:** READY for source configuration work. Historical mobile PR #58 (closed without merge) addressed only the Xcode image pin; verify current source configuration against the release runbook.
- Mobile [#97](https://github.com/FrankPizz10/beer-passport/pull/97) completed BP-106E. [#98](https://github.com/FrankPizz10/beer-passport/pull/98) completed BP-102 / D1 (four-tab navigation), with green CI; [#99](https://github.com/FrankPizz10/beer-passport/pull/99) completed Mobile workflow alignment. These are merged implementation milestones; release verification remains separate.
- Mobile [#92](https://github.com/FrankPizz10/beer-passport/pull/92) merged A1; A2 merged in [#93](https://github.com/FrankPizz10/beer-passport/pull/93). A4/A5 remain approved later milestones, sequenced after D8 artwork contracts.
- Approved and pending implementation — [A4 — API contracts](issues/015-api-contracts.md) and [A5 — Prisma and coordinated releases](issues/016-prisma-releases.md).

## Release blockers

- The deployed API revision and full production migration state are not established by the [iOS release runbook](operations/IOS_APP_STORE_RELEASE_RUNBOOK.md).
- The existing Expo project is accessible per Frank; EAS environment/configuration, worker build settings, signing, remote counters and non-production API/Firebase isolation still need verification. Current iOS marketing version/build are owner-confirmed as 1.0.12 (17); no V2 version is selected.
- Firebase billing standing, Apple App Store Connect access/record/signing details, and applicable service credentials/entitlements still need their documented checks. Membership alone does not establish signing readiness.
- Backup/restore feasibility against the accepted 24-hour RPO and 4-hour RTO has not been demonstrated. Existing backup PR #46 says 15 minutes; reconcile that statement with DEC-005 before treating it as the target.
- Installed-client compatibility, privacy/data-integrity gates, live link checks, native regression, signed candidate, TestFlight and store package remain open.
- No production deployment, database continuity verification, backup restoration, signed candidate or TestFlight validation is claimed here.

## Open pull requests requiring attention

Targeted reconciliation on 2026-12-14 covered open PRs across the hub and five application repositories. CI states below are historical check-run results from that reconciliation; refresh relevant PR status before acting; “no checks” means GitHub reported zero check runs.

| Repository / PR | BP task | Current status and CI | Remaining acceptance criteria | Recommended disposition |
|---|---|---|---|---|
| [Hub #44](https://github.com/FrankPizz10/beer-passport-project/pull/44) | Historical BP-101/BP-107 | Open; no CI checks reported | Preserve code-first/reuse inventory and evidence gaps; obsolete sequencing superseded by this plan | Leave PR unchanged; this plan is the active authority |
| [Hub #38](https://github.com/FrankPizz10/beer-passport-project/pull/38) | Historical prototype QA | Open; no CI checks reported | Preserve useful matrix and visual evidence/limitations; do not turn Figma evidence into native proof | Leave PR unchanged; future screen acceptance uses this plan |
| [Server #82](https://github.com/FrankPizz10/beer-passport-server/pull/82) | BP-201 / D4a | Open at `ea2205ea98090f527ddf399999dddc651a6acc5a`; prior recorded CI failures require fresh check inspection | Repair existing PR and add required contract/migration tests; foundation is relaunch-critical development | Continue existing PR; server-first; no production rollout |
| [Admin #71](https://github.com/FrankPizz10/beer-passport-admin/pull/71) | BP-201 / D4b | Open at `3e446fdd2386d3c512ac1ec049fb01531bbf4a6a`; prior recorded CI failures require fresh check inspection | Repair mirror after server schema settles; retain separate generated client and role checks | Continue existing PR; no duplicate schema work |
| [Admin #46](https://github.com/FrankPizz10/beer-passport-admin/pull/46) | BP-006 | Open; API checks and vulnerability scan passed; deployment skipped | Align its 15-minute RPO language with accepted 24-hour RPO, then prove restore and timed 4-hour RTO; no operations have run | Continue review after owner review of the target discrepancy; do not deploy/activate from this PR |

No existing PR was modified, closed, replaced or merged for this assignment. Check results are not evidence of deployment.

## Recently completed

- **BP-001 — local development restoration:** mobile PR [#78](https://github.com/FrankPizz10/beer-passport/pull/78) merged 2026-12-14. Earlier simulator cache/package repairs are in merged PRs [#76](https://github.com/FrankPizz10/beer-passport/pull/76) and [#77](https://github.com/FrankPizz10/beer-passport/pull/77). Owner confirmation covers local readiness; comprehensive native regression stays under BP-013.

## Pending decisions

- DEC-006/007 approved 2026-12-23 supersede DEC-002/003; see [decisions](LAUNCH_DECISIONS.md) and [implementation plan](product/redesign/Heritage_2.0_Implementation_Plan.md).
- DEC-006 visible tab labels are amended to Home, Discover, Updates, Passport. Mobile #98 implemented Activity; track the Updates label follow-up in D2c. DEC-009 approves flat duotone art and marks avatar visual design complete. Frank has owner-confirmed avatar provenance/rights (ART-06) and approved fitted ingestion derivatives with local-only previews (ART-07). These decisions do not authorize ingestion; it remains dependent on D4a/b/c. Eight source variants exceed the strict 80% circle and must not be treated as compliant; masters remain unchanged. See the [design standard](product/redesign/Heritage_Flat_Duotone_Design_Standard.md). ART-01 coverage is complete: Frank reports approved UI-01–UI-04, HERO-01 and VISA-01–03 assets covering audited Home/Passport gaps; no further avatar or Home/Passport icon design is needed. Separate Mobile integration tasks are D3a Home and D3b Passport after D2a.
- Rendering values still need visual calibration; Frank approves material visual/architecture choices and production activation.
- Current marketing version/build and EAS remote counters are separate facts; Frank chooses the V2 public version when the release process reaches that gate.

## Next recommended action

Resume D2a — shared layout and accessibility — from the authoritative plan after confirming prerequisites and current remote state. D1 navigation structure is merged; the approved Updates label still needs its D2c follow-up. D3a Home and D3b Passport can follow D2a using approved flat artwork. Managed artwork ingestion follows D4a-D4c and its recorded decisions. A4/A5 follow D8.

## Agent handoff rules

- Read [AGENTS.md](AGENTS.md), this status page, the assigned backlog task, its dependencies and relevant accepted decisions.
- Before implementation, reconcile overlapping branches, open/recently merged PRs and implementation documentation; prefer finishing or verifying existing work.
- Follow repository-specific instructions, use one bounded task per implementation PR, and report verification evidence plus proposed status changes.
- Record owner-confirmed observations as such; never claim tests, deployment or completion without evidence. Never mark incomplete acceptance criteria DONE.
- Do not deploy, modify production, merge PRs or take other gated release actions without Frank's explicit authorization. Frank merges.
- After Frank merges a milestone, the orchestrator verifies the merge and prepares the hub status update before dispatching any dependent milestone. Frank reviews and merges the status change; if a documentation PR is pending, the orchestrator includes the verified merge and corrected next assignment in any handoff. Record the task ID, PR, merge commit, acceptance evidence and remaining gaps in the backlog, and reconcile this summary and the plan if their sequencing or status would conflict. Batch unrelated status updates where practical; do not defer a correction that would misroute the next agent.
- Before accepting a task, compare its ledger status with the assigned milestone, current branch and relevant merged PRs. If verified merge evidence disagrees with the ledger, record the discrepancy and tell the orchestrator; avoid repeating completed implementation. Do not mark incomplete acceptance criteria DONE.

## References

- [Launch backlog](LAUNCH_BACKLOG.md) · [Launch decisions](LAUNCH_DECISIONS.md)
- [iOS App Store release runbook](operations/IOS_APP_STORE_RELEASE_RUNBOOK.md)
- [Expo/EAS recovery plan](operations/EXPO_EAS_RECOVERY_PLAN.md)
- [Heritage audit and implementation matrix](product/redesign/Heritage_Prototype_Audit_and_Spec.md)
- [Code-first transition review (open PR #44)](https://github.com/FrankPizz10/beer-passport-project/pull/44)
- [System overview](SYSTEM_OVERVIEW.md)

## Milestones

M0 — Launch coordination · M1 — Development and production readiness · M2 — Heritage mobile redesign · M3 — Integration and regression testing · M4 — Signed build and TestFlight · M5 — Controlled production release · M6 — Post-launch improvements
