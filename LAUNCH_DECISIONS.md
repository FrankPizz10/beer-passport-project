# BeerPassport Launch Decisions

Last updated: 2026-12-14

These owner-approved decisions establish relaunch scope and engineering objectives. They do not authorize deployments, production changes, migrations, PR merges, paid services or other separately gated operations. Preserve historical technical decision records; use this page for the five launch decisions accepted on 2026-12-14.

## DEC-001 — Release platform

**Status: ACCEPTED** · **Owner/date:** Frank, 2026-12-14

Release iOS first. Android publication follows the initial iOS relaunch. Preserve Android compatibility during development.

**Effect:** Sequence store-release work iOS-first while keeping shared product behavior/platform compatibility in development. Android publication remains post-launch.

## DEC-002 — Navigation

**Status: ACCEPTED** · **Owner/date:** Frank, 2026-12-14

Use three primary tabs: Home, Discover and Passport. Move Updates access into Home while preserving existing functionality and navigation destinations.

**Effect:** Heritage screen implementation follows the three-tab structure. Do not remove existing Updates behavior or destinations.

## DEC-003 — Artwork launch scope

**Status: ACCEPTED** · **Owner/date:** Frank, 2026-12-14

Use approved bundled artwork and deterministic fallbacks for the initial production release. Defer the complete dynamic artwork database, administration and publishing platform until after launch.

**Effect:** Dynamic artwork work stays outside the initial production critical path. Preserve existing artwork contracts, source material, inventory and implementation. Do not treat in-flight artwork PRs or proposed contracts as authorization to publish artwork or build the full platform for launch.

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

These launch decisions are owner-confirmed. Existing architecture, historical records and artwork contracts remain in force where they do not conflict with this page. If an implementation document contains a direct conflict, record the exact conflict and update it through its normal review path; do not silently rewrite historical evidence. The [technical decision index](TECHNICAL_DECISIONS.md) remains authoritative for the existing TD records.
