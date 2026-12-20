# 008 — API and database ownership

Accepted by Frank on 2026-12-20 following the engineering audit and coordinated release review. Implementation pending.

## Decision

Keep the mobile and admin APIs independently deployable on the existing Lightsail host with shared PostgreSQL. Keep the separate repositories. The server owns mobile HTTP contracts and the canonical Prisma schema and migrations. Admin owns its HTTP contract, projections and role-specific access. Each service generates its own Prisma client from a pinned schema revision. Each application retains runtime response validation and its own authorization boundary.

Start with executable contract examples, then OpenAPI 3.1, generated TypeScript types and local Swagger UI. Extend the admin repository's coordinated workflow to support selective and combined releases with one migration authority. Frank retains merge and production approval.

## Rationale and alternatives

Hand-maintained copies already disagree on dates, visibility, enum values and fields. Shared database models cannot express different public and privileged response shapes. Combining APIs or moving to a monorepo adds release and permission changes without resolving installed-client compatibility. A registry or new database repository would add publication overhead before it is needed.

## Consequences

Pin compatible revisions, test both consumers, and retain separate credentials and least-privilege grants. A schema artifact grants no database access. No additional infrastructure is assumed. See [A4](../issues/015-api-contracts.md), [A5](../issues/016-prisma-releases.md) and [launch decisions](../LAUNCH_DECISIONS.md). Approval covers engineering scope only. Production writes, deployments, access changes, paid services and merges require separate owner action.
