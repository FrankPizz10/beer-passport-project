# BeerPassport Launch Status

R0 integration handoff updated 2026-12-29. Other launch evidence is dated in its linked records.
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

- Mobile #100 (D2a) and #101 (D2b) merged; native acceptance gaps remain. [#102](https://github.com/FrankPizz10/beer-passport/pull/102) merged D3a Home and Frank accepts the visual result. [#103](https://github.com/FrankPizz10/beer-passport/pull/103) merged Passport stamps, with no empty next-stamp slot.
- Muse reports approved Discover, Updates and Login concepts and complete artwork packages. [#104](https://github.com/FrankPizz10/beer-passport/pull/104) merged Discover (reported green CI, 226 Jest tests, verified standard iPhone 18 Pro Max Day/Night; compact/Android deferred). [#105](https://github.com/FrankPizz10/beer-passport/pull/105) is open for Updates. Login D3e is next; see the [design standard](product/redesign/Heritage_Flat_Duotone_Design_Standard.md) and [Heritage plan](product/redesign/Heritage_2.0_Implementation_Plan.md). Dedicated compact 17e review is deferred by Frank; record unverified criteria for D8.
- Six remaining design groups approved Dec 29 (ART-10): Beer Detail, Collections, Friends/Search/Profiles, Account/onboarding, Brewery/Category and Shared states. D3f–D3k are proposed dispatch tasks; Drive packages and handoffs are linked in the design standard. Corresponding beer artwork uses real approved product art, category/style art, then AV-10 fallback across beer surfaces.
- Avatar fitted-derivative disposition remains approved under ART-07. Ingestion, admin publication and avatar integration still await D4–D7.

## Release blockers

- The deployed API revision and full production migration state are not established by the [iOS release runbook](operations/IOS_APP_STORE_RELEASE_RUNBOOK.md).
- The existing Expo project is accessible per Frank; EAS environment/configuration, worker build settings, signing, remote counters and non-production API/Firebase isolation still need verification. Current iOS marketing version/build are owner-confirmed as 1.0.12 (17); no V2 version is selected.
- Firebase billing standing, Apple App Store Connect access/record/signing details, and applicable service credentials/entitlements still need their documented checks. Membership alone does not establish signing readiness.
- Backup/restore feasibility against the accepted 24-hour RPO and 4-hour RTO has not been demonstrated. Existing backup PR #46 says 15 minutes; reconcile that statement with DEC-005 before treating it as the target.
- Installed-client compatibility, privacy/data-integrity gates, live link checks, native regression, signed candidate, TestFlight and store package remain open.
- No production deployment, database continuity verification, backup restoration, signed candidate or TestFlight validation is claimed here.

## Integration reconciliation

[R0 evidence and acceptance table](product/redesign/Heritage_2.0_Integration_Baseline.md) records exact branch heads, PRs and CI. Mobile #105 is open with green CI, not merged. Server #82/#86 and admin #71/#75 merged into staging, not their release branches. Server #87 is open for local storage only. Admin #70 scanner is merged. Staging integration does not establish production readiness.

| Open PR | Disposition |
|---|---|
| [Hub #38](https://github.com/FrankPizz10/beer-passport-project/pull/38), [#44](https://github.com/FrankPizz10/beer-passport-project/pull/44) | Historical prototype and code-first evidence; no checks reported. Preserve unchanged. |
| [Mobile #105](https://github.com/FrankPizz10/beer-passport/pull/105) | Frank reviews D3d; unread/request native visuals remain unverified. |
| [Server #87](https://github.com/FrankPizz10/beer-passport-server/pull/87) | Frank reviews D5a storage; CI passed. Ingestion follows storage and schema integration. |
| [Admin #46](https://github.com/FrankPizz10/beer-passport-admin/pull/46) | BP-006 remains open. Reconcile 15-minute RPO text with DEC-005 (24h RPO, 4h RTO); isolated restore evidence remains required. |

No PR was modified or merged during R0. CI is scoped to the cited heads; no deployment is claimed.

## Recently completed

- **BP-001 — local development restoration:** mobile PR [#78](https://github.com/FrankPizz10/beer-passport/pull/78) merged 2026-12-14. Earlier simulator cache/package repairs are in merged PRs [#76](https://github.com/FrankPizz10/beer-passport/pull/76) and [#77](https://github.com/FrankPizz10/beer-passport/pull/77). Owner confirmation covers local readiness; comprehensive native regression stays under BP-013.

## Pending decisions

- DEC-006/007 approved 2026-12-23 supersede DEC-002/003; see [decisions](LAUNCH_DECISIONS.md) and [implementation plan](product/redesign/Heritage_2.0_Implementation_Plan.md).
- DEC-006 visible tab labels are Home, Discover, Updates, Passport. Mobile #98 implemented Activity; #105 implements the Updates label but is still open. DEC-009 approves flat duotone art and marks avatar visual design complete. Frank has owner-confirmed avatar provenance/rights (ART-06) and approved fitted ingestion derivatives with local-only previews (ART-07). These decisions do not authorize ingestion; it remains dependent on D4a/b/c. Eight source variants exceed the strict 80% circle and must not be treated as compliant; masters remain unchanged. See the [design standard](product/redesign/Heritage_Flat_Duotone_Design_Standard.md). ART-01 coverage is complete: Frank reports approved UI-01–UI-04, HERO-01 and VISA-01–03 assets covering audited Home/Passport gaps; no further avatar or Home/Passport icon design is needed. Separate Mobile integration tasks are D3a Home and D3b Passport after D2a.
- Rendering values still need visual calibration; Frank approves material visual/architecture choices and production activation.
- Current marketing version/build and EAS remote counters are separate facts; Frank chooses the V2 public version when the release process reaches that gate.

## Next recommended action

**D3e — Flat Login**, after Frank merges #105 and the mobile release head is verified. Use the [approved Login handoff](https://drive.google.com/file/d/18FkZQLhEgrVjjiemKg52sBEEPtTArvOv/view); preserve provider, recovery and registration behavior. Continue D3f → D3g → D3h → D3i → D3j → D3k in order. Server #87 storage review and admin manifest preparation can proceed independently. D5 ingestion follows settled storage and D4 staging schemas; D6 → D7 → D8 precede A4/A5.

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
