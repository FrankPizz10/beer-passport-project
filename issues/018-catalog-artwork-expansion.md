# 018 — Catalog expansion and beer artwork

Status — Open, 2026-12-31. Architecture proposal awaiting Frank’s decisions.

## Objective and problem statement

Expand the catalog with evidence-backed AI suggestions and explicit owner approval. Publish reusable artwork defaults independently of catalog imports. Reduce legacy photo review work while preserving historical data.

## Evidence and current behavior

The [consolidated plan](../product/redesign/catalog-artwork-review/README.md) links the audit, candidate and artwork tasks, and Drive inventory. Local catalog data differs from the Hub baseline. Production counts and full source bundles remain unverified.

## Scope and non-goals

Coordinate entity matching, entity-only manifests, Admin review, artwork mapping and mobile rendering. Preserve P3 ownership and the [Heritage artwork roadmap](../product/redesign/Heritage_Artwork_Completion_Roadmap.md). Production changes, new infrastructure, automated publication and destructive data changes remain outside this proposal.

## Affected repositories

Hub owns planning and evidence. Admin owns review and mapping UI. Server owns import integrity and resolver coverage. Mobile owns canonical rendering. Muse owns visual qualification and proposed mappings.

## Dependencies and risks

Recover source bundles and verify the intended catalog before mapping IDs. Reconcile staging and release branch ancestry. Preserve existing approval and privacy boundaries. See the [evidence report](../product/redesign/catalog-artwork-review/Evidence.md) for limitations.

## Proposed approach

1. Run C0 and M1 independently. Continue existing P3 work within its scope.
2. Implement C1/C2 and C3 with synthetic tests. Prepare M2/A1 and P6 independently.
3. Run separately authorized local pilots, then review measured outcomes before scaling.
4. Coordinate P7/P9/P10 with the existing Heritage plans. Prepare a separate production authorization packet.

## Acceptance criteria

- Reconcile candidate counts and source lineage, including unresolved records.
- Demonstrate no duplicate inserts, stale approvals or photo writes in entity-only imports.
- Report scene and glassware coverage separately, including bundled fallbacks.
- Verify guarded assignments and rollback, Day/Night rendering and legacy compatibility.
- Record owner decisions, actual test evidence and remaining release gates.

## Test plan

Use disposable PostgreSQL integration tests, focused repository checks and native acceptance under the Hub mobile policy. Record commands, heads and results per PR. No implementation tests have run for this proposal.

## Documentation updates

Maintain the linked task handoffs and update project state when implementation evidence changes.
