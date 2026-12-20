# A4 — Shared mobile API contracts

Open · Approved by Frank 2026-12-20 · Implementation pending · [Decision 008](../decisions/008-api-and-database-contracts.md)

## Objective and scope

Make changes to serialized HTTP behavior detectable before merge. Start after A3 with the Brewery and Category routes for BP-106E. Prioritize the catalog pilot before the screens. Expand by domain without making the full migration a launch prerequisite. Keep the current typed client, Firebase refresh, error handling, Zod transforms and query isolation. Admin's separate HTTP specification is later work. No database, production routing or authentication changes.

BP-105C encountered ISO last_mod values where mobile expected numbers. BP-106C required a second lookup for privacy. See [audit findings 1–8](014-engineering-efficiency.md#contracts-and-data). Confirm against current source before each slice.

## Implementation order

| Step | Owner and files | Acceptance evidence |
|---|---|---|
| A4.1 | Server src/Routes/{breweries,beers,users,friends,notifications,collections}.ts and mobile features/catalog, features/social, api/ | Map method, path, authorization, status, request, response, prohibited fields, consumers and legacy exceptions. Capture synthetic responses through real handlers and JSON serialization. Start with detail and beer lists for both catalog screens. |
| A4.2 | Server proposed docs/openapi/ and package.json | Pin compatible tools, validate OpenAPI 3.1 locally, assign stable operation IDs and document security, nullability, errors, timestamps and IDs. Keep one authoritative spec per API. |
| A4.3 | Server test/Routes/ and docs/openapi/ | Document and validate the catalog pilot first. Expand to collections, profile, friendships and notifications. Check actual serialized responses against the spec. Fail on unexpected sensitive fields. |
| A4.4 | Mobile proposed api/generated/, api/schemas/ and __tests__/api/ | Generate wire types with openapi-typescript from a reviewed server revision. Pin SHA and digest. Reproduce output in a clean checkout. Preserve runtime decoders and separate wire and UI types. |
| A4.5 | Both .github/workflows/ci.yml and existing scenario suites | For each domain reject stale generated output and incompatible spec changes. Exercise old and new clients against candidate responses and new clients against the supported prior server. Demonstrate a failing mutation and passing baseline. |
| A4.6 | Server local docs command and readme.md | Serve Swagger UI on loopback only with synthetic examples. No production route, stored tokens or live write examples. Document regeneration, review and rollback. |

Use reviewed snapshots with provenance if CI cannot fetch another private repository. Never give CI extra credentials implicitly. Produce linked PRs with producer support first and explicit fallback compatibility. Reuse B4 evidence and the OpenAPI portion of C3 in [issue 014](014-engineering-efficiency.md). Avoid duplicate work.

## Required regression cases

- Detail 404 for archived/missing records, empty lists, malformed bodies and independent request failures. Category beer results default to 20 trending items.
- ISO dates and supported numeric legacy values. Preserve minimal ID lookup, require matching ID and privacy in the name response. Deny protected views when evidence is missing.
- Invalid identity 401, verified missing self 404, permission denial 403. Follow creation 202 remains pending. Confirmed-only reads cannot prove absence of a pending request. No target inference from notification text.
- Apply DEC-004 for at least 90 days after public relaunch. Submit evidence to BP-007 and BP-009. A passing spec diff alone cannot close those gates.

Estimated 4.5–8.5 engineering days for initial mobile scope, excluding review. Main risks are generated drift, false confidence from fixtures and accidental projection expansion. Start a fresh server Codex thread with Luna Medium for A4.1. Link a mobile thread for consumer work. Escalate authorization decisions to Frank. Record tested revisions, commands, skips and remaining gaps in the PR and update the launch ledger at milestones.
