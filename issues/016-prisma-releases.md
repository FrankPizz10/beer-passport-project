# A5 — Canonical Prisma schema and coordinated releases

Open · Approved by Frank 2026-12-20 · Implementation pending · [Decision 008](../decisions/008-api-and-database-contracts.md)

## Evidence and boundaries

[A5.1 audit](../operations/A5_1_PRISMA_RELEASE_AUDIT.md) records source, release receipts and read-only production checks. Server owns the PostgreSQL migration chain. Admin uses a Prisma 4 schema copy lacking earned timestamps, follow requests and the notification enum value. Current deployed digests, runtime schema and ledger remain unknown. The failed [release run](https://github.com/FrankPizz10/beer-passport-admin/actions/runs/47597418032) passed migration/deploy and timed out on public verification. No retry or production action is authorized.

## Implementation order

| Step | Scope and dependencies | Acceptance evidence | Rollback risks |
|---|---|---|---|
| A5.2 | Admin feature PR from master. Upgrade CLI/client to the reviewed Server Prisma 7 version, add the matching PG adapter, move datasource configuration and adapt the viewer and five scoped writers. Start with a pinned Server schema input for isolated generation and record its SHA. Preserve each role's separate URL and disabled-writer behavior. | Generate and build the Docker image and TypeScript. Run unit tests and disposable PostgreSQL tests for viewer reads, scoped writes, denied writes and disabled writers. Exercise missing columns and enum decoding. Measure or bound per-client pool sizes and aggregate connections. No production migration, grant change or deployment. | Prisma engine and pool behavior change. Reverting the app image is safe only if its schema and grants remain compatible. Keep prior image and role boundaries. |
| A5.3 | After A5.2, Server and Admin PRs publish/export schema inputs pinned by SHA and digest and generate independent clients. Replace the machine-specific drift script with deterministic checks. Inventory the eight Admin SQL mirrors and role scripts against Server migrations before retiring duplicate application paths. | CI detects deliberate field and enum drift, verifies the pinned input and preserves applied migration checksums, SQL-only constraints and role verifiers. Server migrations remain the only deployable migration chain. | Never rewrite applied history or run both SQL copies. A schema artifact gives no database privileges. Roll back the pin and clients together after compatibility checks. |
| A5.4 | After A5.3, extend both CI workflows using disposable PostgreSQL 16 and existing B5 tests. Exercise empty and representative previous databases with current and prior supported API images. | Apply migrations once and verify reapply skips. Test enum decoding, badge history, privacy, role projections and denied writes for both APIs. Deliberate incompatible drift fails. Record image and schema identities and cleanup results. | Image rollback cannot reverse schema or data changes. Require expand/contract compatibility and stop on uncertain writes. |
| A5.5 | Admin workflow and release scripts, after A5.4. Add selective and combined release modes and shared production serialization. | Validate all selected artifacts, approval and compatibility before writes. Preserve OIDC, host secrets, snapshot, role and attestation controls. Test modes without dispatching production. | Independent frontend publication and partial deploys can expose incompatible contracts. Retain compatible images and gate dependent UI. |
| A5.6 | Runbooks and BP-006/BP-007 after A5.5. Rehearse isolated failure and recovery. | Inject migration, deploy, route timeout and rollback failures. Record stage outcomes, artifact IDs and affected services. Verify separate data-volume restore against DEC-005 objectives. | A snapshot alone does not prove restoration. Stop on uncertain writes and obtain separate recovery approval. |

## Release matrix

| Mode | Scope |
|---|---|
| Server only | Existing schema compatible, deploy reviewed server image only |
| Admin API only | Existing schema compatible, deploy reviewed admin image only |
| Database plus affected APIs | Confirm backup and fresh snapshot, apply one migration set, verify grants, deploy affected compatible images |
| Full coordinated | Pin both commits and images, migrate once if needed, deploy both APIs in tested order and verify frontend compatibility before exposing dependent UI |

For every mode verify both APIs, DB-backed behavior and expected authorization rejection. Admin health alone cannot establish route availability. Account for independent Netlify publication with backward-compatible UI or a reviewed publication gate. Prefer additive schema changes, backfill separately, and remove old fields only after supported consumers retire. An image rollback cannot undo database changes. Stop on uncertain writes, inspect the ledger and use a separately approved recovery plan.

Estimated 6.5–14 engineering days excluding review. Start a fresh hub thread for A5.1 using existing BP-002 evidence and beerpassport-agent only. Use Luna Medium for bounded checks and Astra High for migration and release design. Separate implementation PRs by repository and risk. Frank approves merges, production operations, permissions and any new costs separately. No production workflow dispatch is authorized by this brief.
