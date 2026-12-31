# BeerPassport Launch Decisions

Last updated: 2026-12-31

These owner-approved decisions establish relaunch scope and engineering objectives. They do not authorize deployments, production changes, migrations, PR merges, paid services or other separately gated operations. Preserve historical technical decision records; use this page for accepted launch decisions and their dated amendments.

## DEC-001 — Release platform

**Status: ACCEPTED** · **Owner/date:** Frank, 2026-12-14

Release iOS first. Android publication follows the initial iOS relaunch. Preserve Android compatibility during development.

**Effect:** Sequence store-release work iOS-first while keeping shared product behavior/platform compatibility in development. Android publication remains post-launch.

## DEC-002 — Navigation (superseded 2026-12-23)

**Status: ACCEPTED** · **Owner/date:** Frank, 2026-12-14

Historical decision: use three primary tabs: Home, Discover and Passport. Move Updates access into Home while preserving existing functionality and navigation destinations.

**Historical effect:** Heritage implementation followed the three-tab structure. This instruction is superseded by the four-tab decision below; preserve the original rationale/history, not its active implementation direction.

## DEC-003 — Artwork launch scope (superseded 2026-12-23)

**Status: ACCEPTED** · **Owner/date:** Frank, 2026-12-14

Historical decision: use approved bundled artwork and deterministic fallbacks for initial release; defer the dynamic platform until after launch.

**Historical effect:** Dynamic work was deferred. Superseded by the managed artwork relaunch requirement below. Existing PRs/contracts remain subject to review and separate production activation approval.

## DEC-006 — Heritage 2.0 navigation and usability

**Status:** CTO-approved 2026-12-23.

Initial approval (2026-12-23) specified four tabs Home, Discover, Activity, Passport, with Activity replacing Updates. **Amended by Frank on 2026-12-23:** the approved visible tab labels are Home, Discover, Updates, Passport. Updates retains Notifications and Friends functionality. No messaging or new social feed. Keep React Navigation, nested native stacks, independent tab histories and shared detail implementations. Preserve contextual/Android Back, cold deep links, tab reselection/state preservation, authentication/version gates, analytics and data behavior. Auth and intentionally modal workflows are exceptions to ordinary authenticated tab access. D1 implementation in Mobile #98 used Activity; the label amendment requires a follow-up mobile change and this record does not claim it has shipped. The approved usability/accessibility screen matrix and coverage requirements are in the [authoritative Heritage 2.0 implementation plan](product/redesign/Heritage_2.0_Implementation_Plan.md).

## DEC-007 — Managed Heritage artwork for public relaunch

**Status:** CTO-approved 2026-12-23.

Managed artwork development is required before public BeerPassport 2.0 relaunch and before general A4/A5 adoption. Preserve and repair server #82 and admin #71; do not rebuild their architecture. Preserve merged admin #70 scanner/manifest capability. Apply the owned-artwork resolution, visa, avatar, compatibility, storage and admin requirements in the authoritative plan and linked mapping contract. Development approval does not authorize production activation, infrastructure/permission changes or additional spend. Frank approved the [P0–P10 completion direction](product/redesign/Heritage_Artwork_Completion_Roadmap.md): continue on staging, retain owner-only mutations and granted-admin read/preview, bundle fixed UI, and use managed catalog/hero/stamp/avatar roles. Plan a controlled freeze of new legacy photo approvals with explicit in-flight disposition; timing and exceptions require review. Preserve legacy API/data and server-confirmed earned state, privacy and progress. Release promotion and production storage activation remain separately approved.

## DEC-009 — Heritage flat duotone artwork and approved avatar catalog

**Status:** CTO-approved 2026-12-23. See [durable decision record](decisions/009-heritage-flat-duotone-artwork-and-avatars.md) and [design standard](product/redesign/Heritage_Flat_Duotone_Design_Standard.md) for visual details, package evidence, owner-confirmed provenance/rights, approved derivative fitting, and remaining ingestion gates.

## DEC-004 — Installed-client compatibility

**Status: ACCEPTED** · **Owner/date:** Frank, 2026-12-14

Maintain compatibility with the current installed client and BeerPassport 2.0 concurrently for at least 90 days after the public relaunch. Reassess using actual adoption and operational evidence.

**Effect:** Server changes and rollout evidence must account for both client populations during the window. The window begins at public relaunch, not at a merge or TestFlight build.

## DEC-005 — Recovery objectives

**Status: ACCEPTED** · **Owner/date:** Frank, 2026-12-14

Recovery Point Objective (RPO): 24 hours maximum. Recovery Time Objective (RTO): 4 hours.

**Effect:** These are accepted engineering targets whose feasibility must be demonstrated through appropriate evidence. They do not certify current backup coverage or restore performance.

**Reconciliation note:** Open Admin PR #46 describes a 15-minute RPO as an approved target. That statement conflicts with this owner-accepted 24-hour maximum and must be reconciled during PR review; this documentation does not modify that PR. The proposed backup schedule, restore procedure and any operational activation remain separately gated.

## Authority and precedence

These launch decisions are owner-confirmed. DEC-006 supersedes DEC-002 and its 2026-12-23 amendment sets the active Updates tab label; DEC-007 supersedes DEC-003; DEC-009 records current artwork direction. Retain historical rationale and evidence, while active implementation follows these decisions and the [authoritative plan](product/redesign/Heritage_2.0_Implementation_Plan.md). Existing decisions DEC-001/004/005 remain in force. The [technical decision index](TECHNICAL_DECISIONS.md) remains authoritative for TD records.
