# AG1 · Catalog and artwork agent interface

Design proposal for Frank, 31 December 2026. Documentation only. No service, credential, grant, import or production change is authorized.

## Scope

Expose three read-only tools over a verified local snapshot. An agent can inspect catalog records, find possible matches and explain published artwork inheritance. It can write suggestions to a local report for human review. It cannot select candidates, approve facts or rights, ingest assets, publish assignments, change users or execute imports. Keep Lightsail, PostgreSQL and existing REST APIs. Run matching locally.

## Existing interfaces and gaps

Reviewed the following source at Server staging/2.0 (`ec201a7`) and Admin staging/2.0 (`f5206d3`) on 31 December. These branches are implementation evidence, not proof of deployment.

| Existing surface | Reuse and limit |
|---|---|
| Server `/api/v1/discovery/search`, `/api/v1/beverages/:id` | Authenticated consumer search/detail. Search is paged and excludes archived rows, so it cannot establish complete identity coverage. |
| Server `/api/v1/artwork/:type/:id?theme=day\|night` | Published resolver for catalog targets, with signed derivatives. Do not use user/avatar routes for agents. |
| Server `/admin/artwork/assets`, `/assets/:id`, `/resolution`, `/assignments/current` under `/admin/artwork` | Existing admin reads and current pin lookup. Asset list uses ID keyset pagination. Resolution uses the same resolver. Admin authorization and signed URLs are broader than this agent needs. |
| Admin `/admin-api/v1/catalog/{beers,breweries,styles,categories}` and detail routes | Read-only catalog routes with offset pages, generally excluding archived rows in lists. Beer detail can expose owner-only usage counts and collection memberships. Do not pass through raw responses. |
| Admin `/admin-api/v1/discovery/batches/:id/candidates`, candidate detail, `/match-suggestions`, `/review-intent`, `/decisions` | Staged review and bounded advisory matching exist. A non-exhaustive scan is not clearance. Use these workflows for reviewers. |
| Admin discovery manifest and catalog change routes, Server artwork mutation routes | Existing approval and execution boundaries remain authoritative. No agent mutation proxy. |

Source references are `src/Routes/{discovery,catalogArtwork,artwork}.ts`, `src/Artwork/{resolver,authorization}.ts` on Server and `server/src/routes/{catalog,discovery,discoveryMatch,discoveryDecisions,discoveryManifests,catalogChanges}.ts` plus `server/src/discoveryManifestCore.ts` on Admin. Admin catalog pagination defaults to 25, capped at 100, and uses offset. The manifest fingerprint covers beers, breweries, styles, categories and beverage images with counts and MD5, excluding beer search vectors. It is useful for import guardrails but does not cover artwork assignments or staged review state.

[PR #71 C0](https://github.com/FrankPizz10/beer-passport-project/pull/71) remains open at review time. Its read-only production inventory found 5,894 beers, 1,339 breweries, 147 styles and 14 categories, one staged batch of 6,817, eight decisions and intents, and no manifests. Original bundles and candidate-level overlap remain unverified. These figures are dated evidence, never fixed limits or authority to export production. Local IDs and counts differ. Use verified environment-specific IDs.

## Tool contracts

The following names are proposed local CLI operations, not deployed endpoints. JSON examples use synthetic IDs and abbreviated digests for readability. Examples show response shapes, with optional fields omitted for brevity. Wire digests must be 64 lowercase hexadecimal characters. Every response carries `contract_version: 1`, `snapshot_id` and an operation-specific result. Reject unknown fields, invalid IDs and unsupported versions. IDs are positive PostgreSQL integer IDs except opaque source keys. Limit strings and escape output as data.

| Tool | Input | Output and behavior |
|---|---|---|
| `catalog.page` | `snapshot_id`, `kind` in beer, brewery, style, category, optional opaque `cursor`, `limit` 1–100 (default 50) | Ordered IDs and allowlisted catalog fields, `next_cursor` or null, total for kind. Include archived state and stored relationship IDs. |
| `catalog.match` | `snapshot_id`, bounded candidate with source key, payload hash, name, producer, optional style, ABV and GTIN plus evidence references | Ranked existing IDs with reasons, scan scope, `exhaustive`, proposed action and review reasons. Local deterministic suggestions only. Return hold on ambiguous producer, conflicts or incomplete coverage. |
| `artwork.explain` | `snapshot_id`, target type beer, brewery, style or category, numeric ID, theme day or night | For each applicable role return winning source, assignment and asset/version IDs when available, variant, fallback and inheritance path. Metadata only, no URL, storage key or mutation. Brewery supports scene only. |

Catalog fields are ID, name, archived state, brewery/style/stored category IDs, ABV, IBU, SRM, validated GTIN or null, discontinued state and last modification where applicable. Include style parent category separately. Keep raw source values and provenance in restricted local input when needed; exclude user records, counts, memberships, free-form logs and secrets. Missing values remain null. No image fetch or inference of package size from a barcode.

Example `catalog.page` response

```json
{"contract_version":1,"snapshot_id":"<sha256>","kind":"beer","results":[{"id":42,"name":"Harbor Pale","brewery_id":7,"style_id":3,"cat_id":2,"abv":5.2,"gtin":null,"archived":false,"discontinued":false}],"total":1,"next_cursor":null}
```

Example `catalog.match` response

```json
{"contract_version":1,"snapshot_id":"<sha256>","source_key":"fixture:17","payload_sha256":"<sha256>","action":"hold","brewery_id":null,"possible_beer_ids":[42],"evidence":[{"beer_id":42,"reason":"name_match"}],"exhaustive":false,"reasons":["producer_uncertain","scan_incomplete"],"rules_version":"1"}
```

Match inputs include field-level evidence pointers to the supplied source record. Preserve meaningful qualifiers, leading zeros and aliases. Validate GTIN checksums and reject placeholders. Resolve producer first and include archived and peer candidates when available. Allowed actions are new, link, correction, duplicate and hold, all advisory. New and link require complete relevant comparisons and corroborated identity. Corrections carry field, before, proposed and source pointer. Never infer origin from a barcode prefix or P17 alone. Cache only by payload, snapshot and rules version. Optional model output is untrusted and validated against the same IDs and evidence. No remote model upload is authorized.

Example `artwork.explain` response

```json
{"contract_version":1,"snapshot_id":"<sha256>","target":{"type":"beer","id":42},"theme":"day","roles":{"scene":{"source":"category_default","assignment_id":8,"asset_id":4,"version":1,"variant":"day","variant_fallback":null},"glassware":{"source":"bundled_fallback","assignment_id":null,"asset_id":null,"version":null,"variant":null,"variant_fallback":null}}}
```

Return `path` and `skipped` arrays per role in the full response. The abbreviated example omits these arrays. Resolve each role independently using Server rules, including requested theme, transparent glassware and sibling-theme substitution. Beer → style → stored category → global → bundled. Flag sibling substitutions as degraded. Do not silently replace a stored category with the style parent. Missing targets return `not_found`; missing snapshot metadata returns `incomplete_snapshot`, never a fabricated fallback.

Errors use `{"error":{"code":"snapshot_mismatch","message":"Restart with a new snapshot."}}`. Other codes include `invalid_request`, `not_found`, `incomplete_snapshot` and `access_denied`. CLI exits nonzero on errors and emits machine JSON to stdout, diagnostics to stderr. Never include raw credentials or signed URLs.

## Invocation and limits

Proposed syntax is `bp-agent catalog page --snapshot FILE --kind beer --limit 50`, `bp-agent catalog match --snapshot FILE --candidate FILE` and `bp-agent artwork explain --snapshot FILE --type beer --id 42 --theme day`. The name is provisional. The CLI validates a snapshot before serving any tool and accepts only local files. It has no write credentials or HTTP execution capability. Candidate files contain a single record with evidence pointers into the supplied source. Bound candidate text and evidence lengths and reject references outside that record. Return a nonzero exit status for invalid input or incomplete required sections. An incomplete comparison can return an advisory hold with `exhaustive: false`.

## Snapshot and pagination

Start with an owner-authorized, scoped read-only export into a private local file. The exporter runs in one PostgreSQL read-only REPEATABLE READ transaction on one connection, with a bounded duration and no writes. Read catalog rows including archived records, relationship labels, published assignment/version/variant metadata and only the requested discovery batch lineage. Include explicit scope and completeness for optional staging and artwork sections. Do not export storage references, masters, signed URLs or users. Reuse existing resolver policy and review code for interpretation. If a needed section is unavailable, label it incomplete and block conclusions dependent on it.

Order each table by primary key. Canonicalize versioned allowlisted records with sorted object keys, UTF-8, explicit nulls and UTC timestamps. Hash each ordered section with SHA-256, then hash a canonical manifest of schema version, opaque environment identifier, scope and section hashes to obtain `snapshot_id`. Record capture time separately. Include assignment, asset/version eligibility, variant metadata and resolver policy version, plus selected staging revisions and lineage in their own hashes. Read all relevant inheritance levels even when the direct assignment exists. Do not include storage references in the digest input exported to the agent. Store counts and verify hashes before use. Existing import fingerprints remain separate and must be rechecked by the importer under its own locks.

Page immutable local data by increasing ID. Bind opaque cursors to snapshot ID, kind, last ID and fixed scope. Reject mismatched cursors and invalid limits. A new capture is a new snapshot. Existing REST offset pages cannot guarantee a consistent live export. Do not combine them into a claimed consistent snapshot. If a future authorized REST export is necessary, serve an immutable, bounded, expiring snapshot or reject drift and restart. No long-lived database transaction across HTTP pages.

## Identity and authorization

Propose a dedicated agent principal with read-only catalog/artwork metadata scope, separate from owner, admin and consumer accounts. Initial CLI reads only the owner-supplied local snapshot and needs no network identity. Export access remains with an authorized human/operator. No credentials are created by AG1.

If live access is later approved, use a distinct service identity verified server-side with an explicit allowlist, audience, expiry and revocation. Authorize only the three scoped read operations and explicitly allowed environments/batches. Do not grant the existing admin role, owner UID, general user access, arbitrary SQL or a database writer. Use a separate least-privilege database reader limited to required columns/views if an exporter runs against a database. Verify token signature, issuer, audience and expiry at the server, then look up the principal in a revocable allowlist. Enforce environment, batch and operation scope on every request, deny by default, and reject mutation methods. Use a distinct route guard and a catalog-only projection if live access is approved. Never accept a caller-supplied role or environment as authority. Existing Firebase admin middleware checks current grants or owner UID and requires a user profile, so it cannot be reused unchanged as a restricted agent identity. The current artwork owner guard remains in force. Credential issuance, database grants and any live integration require separate owner approval.

## Audit and owner boundaries

Record run ID, principal ID where authenticated, environment, snapshot digest, tool and rules versions, timestamps, operation, counts, outcome and reason codes. Store local suggestion reports with input hashes and evidence pointers in restricted files outside Git. Avoid raw payloads, tokens, signed URLs and personal data in logs. Log denied operations without request bodies. Audit export access and retention must be agreed before live use.

A reviewer checks evidence and selects exact candidate revisions in Admin. Existing review intents, pair decisions, manifest hashes and separate owner approval remain authoritative. Operators execute only separately authorized immutable manifests after fresh fingerprint and collision checks. Actual committed IDs come from the import report. Artwork ingestion, approval, publication, rollback and expected-current checks stay in existing owner workflows. Revalidate asset eligibility, target and inheritance before publication. A local suggestion or preview grants no approval. No automated merges, deletions, photo approvals or user-log rewrites.

## Transport

Start with a local CLI consuming a verified snapshot and emitting JSON. This works offline, avoids new hosted services and keeps sensitive exports under operator control. Reuse REST for existing authorized human workflows. Defer MCP until a concrete client needs it. A future local stdio MCP adapter can wrap the same three read-only functions and schemas without network access or new permissions. A remote MCP service, persistent integration or credential issuance needs a separate decision. Do not expose generic HTTP, SQL or shell tools.

## Bounded implementation tickets

These are proposed tickets, each with a separate PR and no production execution.

1. **AG1a · Snapshot exporter and verifier** — Server/Admin owner chooses the repository after checking C1 overlap. Implement scoped read-only export and local validation. Tests use disposable PostgreSQL to prove a concurrent update cannot produce mixed pages, stable hashes across identical data, drift on assignment changes, archived inclusion, bounded failure and zero writes. Reject incomplete or tampered exports. No live connection by default.
2. **AG1b · Local catalog tools** — Implement `catalog.page` and `catalog.match` on verified snapshots, reusing C1 matching where available. Test cursor tampering, cross-snapshot reuse, page bounds, no omissions, ambiguous producers, leading zeros, archived rivals, incomplete scans and deterministic results. Report false-new, false-link and abstentions on a hand-labelled synthetic sample.
3. **AG1c · Artwork explanation** — Implement metadata-only `artwork.explain` using Server resolution rules. Test mixed role inheritance, stored-category disagreement, theme substitution, missing variants, unpublished/withdrawn versions and no signer or storage calls. Compare against Server resolver fixtures. No publication.
4. **AG1d · Integration and audit** — Connect local commands, validate schemas and record bounded run reports. Test denied writes, unknown fields, secret redaction, incomplete snapshots and repeatable CLI exit codes. Document invocation and fixture outputs. Review C1/C2/A1 overlap before implementation. Stop at local acceptance. Live identity or MCP is a separately approved follow-up.

Completion requires the contract tests and a review of the owner boundaries. C0 source recovery and real overlap remain open independently of synthetic acceptance.
