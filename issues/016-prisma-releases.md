# A5 — Canonical Prisma schema and coordinated releases

Open · Approved by Frank 2026-12-20 · Implementation pending · [Decision 008](../decisions/008-api-and-database-contracts.md)

## Evidence and boundaries

A5.1 may start alongside mobile work. A5 does not block BP-106E. Server release/2.0 at 183c6ee uses Prisma 7.10.1 range. Admin master at 36f19f4 uses 4.14.0. Compare server prisma/schema.prisma with admin server/prisma/schema.prisma. The copy lacks earned_at, follow_requests, relations and FOLLOW_REQUEST. Runtime failure needs reproduction.

[December host inventory](../SYSTEM_OVERVIEW.md) describes Caddy, two API containers and one PostgreSQL container on Lightsail with a separate volume. Later read-only checks confirmed a running instance, attached 16 GB disk and both public health responses. Exact current image digests and migration ledger remain unverified.

Admin .github/workflows/coordinated-release.yml deploys server migrations and the mobile API, then probes the existing admin API. Admin CI deploys separately and Netlify publishes independently. At review BP_COORDINATED_RELEASE_ENABLED was true and BP_AUTO_DEPLOY_ENABLED false. [Run 47597418032](https://github.com/FrankPizz10/beer-passport-admin/actions/runs/47597418032) passed the migration/deploy step and timed out during verification. A failed run alone cannot establish rollback or justify a retry.

## Implementation order

| Step | Owner and files | Acceptance evidence |
|---|---|---|
| A5.1 | Hub BP-002, server docs/migration-release-runbook.md, admin docs/ci-cd/COORDINATED_RELEASE.md | Reconcile reviewed SHAs, pinned images, actual deployed digests, migration history, failed step and route behavior read-only. Mark inaccessible evidence unknown. Measure memory and aggregate connection pools where permitted. No redeploy or migration retry. |
| A5.2 | Admin server/package.json, lockfile, Prisma config, server/src/db.ts and role-specific clients | Upgrade to a tested matching Prisma 7 version in isolation. Check adapter, generated imports, Docker build, pooling, read paths and scoped writers. No migration or expanded grants as a side effect. |
| A5.3 | Server prisma/ and admin server/prisma/, server/scripts/check-schema-drift.sh, server/db/migrations/ | Publish or export reviewed schema inputs pinned by SHA and digest. Generate separate clients. Replace machine-specific paths with deterministic checks. Inventory SQL mirrors and role scripts before retiring duplication. Preserve applied history and SQL-only constraints. Server migrations are applied once. |
| A5.4 | Both CI workflows and admin server/scripts/test-*.sh | Migrate disposable PG16 from empty and representative previous state. Test both APIs and prior supported images, enum decoding, badge history, privacy, denied writes and role projections. Deliberate incompatible drift must fail. Reuse B5 evidence. |
| A5.5 | Admin .github/workflows/{coordinated-release,ci,publish-admin-image}.yml and scripts/{migrate-api,deploy-server,deploy-api,verify-public-routes}.sh | Add explicit release selection and a shared production concurrency group. Validate every selected image, environment approval and compatibility before writes. Keep existing OIDC, host-side secrets, snapshot, role and attestation controls. Test each mode without production dispatch. |
| A5.6 | Admin and server release runbooks, hub BP-006 and BP-007 | Rehearse in isolation. Inject migration, deploy, route timeout and rollback failures. Record per-stage outcome, artifact IDs, affected services and last known good state. Verify restore coverage for the separate data volume and DEC-005 objectives. |

## Release matrix

| Mode | Scope |
|---|---|
| Server only | Existing schema compatible, deploy reviewed server image only |
| Admin API only | Existing schema compatible, deploy reviewed admin image only |
| Database plus affected APIs | Confirm backup and fresh snapshot, apply one migration set, verify grants, deploy affected compatible images |
| Full coordinated | Pin both commits and images, migrate once if needed, deploy both APIs in tested order and verify frontend compatibility before exposing dependent UI |

For every mode verify both APIs, DB-backed behavior and expected authorization rejection. Admin health alone cannot establish route availability. Account for independent Netlify publication with backward-compatible UI or a reviewed publication gate. Prefer additive schema changes, backfill separately, and remove old fields only after supported consumers retire. An image rollback cannot undo database changes. Stop on uncertain writes, inspect the ledger and use a separately approved recovery plan.

Estimated 6.5–14 engineering days excluding review. Start a fresh hub thread for A5.1 using existing BP-002 evidence and beerpassport-agent only. Use Luna Medium for bounded checks and Astra High for migration and release design. Separate implementation PRs by repository and risk. Frank approves merges, production operations, permissions and any new costs separately. No production workflow dispatch is authorized by this brief.
