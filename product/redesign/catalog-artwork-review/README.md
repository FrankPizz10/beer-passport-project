# BeerPassport — Catalog expansion and artwork
Architecture proposal for Frank · 31 Dec 2026 · planning only

**One catalog, two independent decisions.** Frank approves a precise set of catalog facts. Separately, he approves artwork and where it can appear. New beers inherit published defaults immediately on resolution. No image scraping, no waiting for a named illustration, no AI writes. Keep PostgreSQL, Admin Discovery, the operator importer, Server artwork and existing local tools. No new hosted service or model subscription.

## Related plans

- [Original beer artwork assignment plan](../Beer_Artwork_Default_Assignment_Plan.md) remains the visual and precedence reference. This packet adds catalog reconciliation, validation and rollout gates.
- [Heritage design and functionality audit](../Heritage_2.0_Design_and_Functionality_Audit_Plan.md) governs the separate mobile audit. Coordinate its artwork acceptance with P6/P7 and P10. Avoid duplicate mobile work.
- [Heritage artwork completion roadmap](../Heritage_Artwork_Completion_Roadmap.md) remains authoritative for P1–P10. This proposal adds catalog tasks and beer artwork mapping. P3 scope remains unchanged.

## Dispatch
Give each agent this page and one numbered task from the linked file. Read applicable AGENTS.md and mandatory Hub context first. Only open the cited modules and tests needed for the task. Return head, scope, counts before/after, tests, unresolved items and next gate. Use one PR per bounded implementation change. This packet grants no execution or publication approval.

| Order | Work | Completion signal |
|---|---|---|
| Now, independent | [C0 evidence](Catalog.md), [M1 Muse](Artwork.md), P6 synthetic client work | Located bundles or precise gaps, catalog fingerprint and quality report, source shortlist and native fixture evidence |
| Now, isolated | Existing P3 owner continues [#97](https://github.com/FrankPizz10/beer-passport-server/pull/97). P4 synthetic previews and P5 can proceed per roadmap | Obtain lifecycle handoff before real acceptance. No other agent uses P3 storage, ports, worktree, scripts or credentials |
| Next | C1 matching and C2 entity-only manifest on synthetic data. M2 mapping checks and A1 coverage | Negative tests fail closed. No candidate needs a photograph. No local ID assumed portable |
| Placement contract | A2 Server scene-owned foreground placement, with Admin and mobile compatibility | [Artwork A2](Artwork.md#a2--scene-owned-foreground-placement) and paired visual checks |
| Pilot | C3 exception review → C4 small import rehearsal. M3 separate local art pilot → P4/P7 real previews | Both require their own owner authorizations. Join only on verified catalog IDs and measure coverage before and after import |
| Scale | Serial catalog cohorts, reusable defaults, then exceptions. P9 photo freeze after P4. Preserve P5/P8 and P10 | Reconciled counts, approved cutover, old-client and restore evidence. BP-010 and production remain separate gates |

**Recommended CTO decisions before implementation**
1. Amend Discovery decision 006 and the image ranking in 005 for an explicit entity-only path. Preserve source/territory evidence and the separate batch 2 priority. No new public photo use. Recommend void and rebuild pending photo-bearing imports after recording disposition, with any exceptions individually authorized.
2. Let Frank select a reviewed cohort in one action with an audit record per candidate, then explicitly approve the resulting immutable manifest. Keep operator execution separate. Start with existing breweries only. Hold new producers and ambiguous identities for individual review.
3. Keep the current role hierarchy. Approve a neutral scene and vessel only after visual review. Decide whether non-beer beverages should use a generic vessel or separate category defaults. No implied package claims.

## Operating boundaries
Recheck heads, open PRs and worktrees before dispatch. Hub main, Mobile release/2.0. Artwork roadmap targets Server and Admin staging/2.0, unlike normal Server release/2.0 and Admin master instructions. Confirm coordinated base for catalog work touching the same code before branching. Avoid parallel implementations on divergent lines. Use Hub ./bp status, doctor, services, runtime and check for each affected repo. Disposable PostgreSQL integration tests supplement local checks. Frank alone merges. Do not edit existing checkouts with unrelated work.

[Evidence and AWS release gates](Evidence.md) · [Catalog tasks](Catalog.md) · [Muse and artwork tasks](Artwork.md) · [Drive metadata](drive-inventory.csv)

[AG1 agent interface design](AG1-Agent-Interface.md) proposes a local read-only interface and bounded implementation tickets.
