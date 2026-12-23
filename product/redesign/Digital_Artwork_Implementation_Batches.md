# Digital Artwork Implementation Batches

> **Historical sequence superseded (2026-12-23):** The approved public-relaunch scope and active sequence are D4a-D8 in [Heritage 2.0 Implementation Plan](Heritage_2.0_Implementation_Plan.md). Preserve this file's useful implementation detail and Batch 2 mapping contract. Batch 1 scanner/manifest is already merged as Admin #70; Batch 3 foundation is represented by open Server #82 and Admin #71. Do not use the old post-launch wording or Batch 1 handoff below as active instructions.

**Status:** Implementation handoff for review; 2026-12-11. Companion to [Digital Artwork and Admin Preview Plan](Digital_Artwork_and_Admin_Preview_Plan.md). Frank reviews and merges PRs. No batch in this document is implemented merely by merging the plan.

## Can this run alongside Figma?

Yes. Inventory tooling, source-contract discovery, and draft data models can proceed while the Figma pilot evolves. Treat design dimensions, crop, foreground positioning, and exact visual fidelity as versioned provisional inputs until the relevant Figma frames and artwork treatments are reviewed. The pilot should inform the implementation; its remaining Passport states do not block the first batch.

Coordinate with the design agent through the audit and stable frame links. Do not modify its Figma frames or overlap its open PR. Recheck current repo bases, PRs, and AGENTS.md before work; use separate branches and isolated worktrees where appropriate. Keep all generated reports and artwork local unless explicitly approved for the repository.

## Decisions and guardrails

- Historical note: the owned-artwork proposal was awaiting approval when this batch plan was written. TD-7 is now reconciled and approved; use the current [technical decision](../../TECHNICAL_DECISIONS.md#td-7-image-fallback-hierarchy-reconciled-2026-12-23) and authoritative plan.
- Digital art approval and catalog item approval are distinct. Existing content matching, validation, duplicate detection, and audit histories survive. Approved defaults should keep ordinary beer approval fast.
- Separate a reusable asset identity, immutable asset versions/derivatives, and role-specific assignments. Do not confuse artwork with server-owned user progress or earned badges.
- The server owns canonical Prisma schema and production migrations; admin's Prisma schema is a read mirror. Admin has a read-only guard and narrowly privileged writer roles; extending rights needs a reviewed rollout and explicit authorization for production changes.
- Existing delivery, signed URL behavior, deployed schema, production roles, current branch heads and costs must be checked before implementation decisions. Assume existing mobile clients depend on current image fields until proven otherwise.
- Avoid adding paid services or runtime image generation without a reviewed cost and operations decision. The hub targets roughly $0–15/month where practical.
- Mobile feature branches start at current origin/release/2.0 and PRs target release/2.0. Server relaunch work targets release/2.0 per its migration documentation. Confirm the admin repository's current policy and target branch before opening its PR; hub docs target main. Never merge on Frank's behalf.
- No production migrations, bucket/permission changes, deployment, mass import, or live records are authorized by this plan. Use synthetic fixtures and a disposable local database for checks. Do not put credentials, signed URLs, user data, or artwork masters into commits or logs.

## Batch 1 — Local vault inventory and mapping foundation

**Start now.** Implement a small local-only tool and documented manifest contract in **beer-passport-admin** (`scripts/artwork-inventory/`). Placement correction, 2026-12-11: Frank's long-term workflow manages and previews owned artwork through admin, and the manifest is the input contract for the Batch 4 import and Batch 5 preview workflow, so the scanner and schema live beside their consumer. The hub remains the planning and decision record; do not add executable artwork tooling here. This is a real implementation deliverable that does not depend on a finished Figma design and does not connect to production. Open a focused PR against admin master. The scanner is not itself the admin integration.

### Inputs and scope

- Read the companion plan, this hub's AGENTS.md, the admin repository's conventions (Python operational scripts under `scripts/` with tests, master integration branch, CI change classification), and the relevant design audit. Use the smallest existing project tooling; avoid a new framework.
- Inventory begins with a user-provided local directory containing exported/copied artwork. Do not build Drive authentication, download files, or alter the Drive vault in this batch. The production vault remains unchanged.
- Recursively enumerate supported raster files and include their relative paths, file names, byte size, format, width, height, alpha-channel presence, and SHA-256. Record whether alpha exists, without asserting the image has transparent pixels unless measured. Handle unsupported or corrupt files as reported errors without crashing the entire scan.
- Create a deterministic, machine-readable manifest schema and example populated entirely with synthetic fixtures. Include candidate role, variant/theme, sheet versus individual/unknown, proposed slot, provenance/source ID or link if supplied, rights/ownership status, status, and notes. Do not automatically infer ownership, approval, or correct object mappings from a filename.
- Permit reviewers to maintain a separate mapping/annotation file keyed by stable manifest ID or content hash; document how renames and changed bytes are detected. Hash collisions or duplicate content should be reported, not silently merged. Do not commit the user's exported asset inventory or proprietary artwork.
- Report incomplete metadata, likely sheets, duplicate hashes, missing paired Day/Night candidates where explicitly grouped, and unassigned roles. Treat heuristic guesses as suggestions. No code-generated mapping should publish data or assume Drive IDs from local paths.
- Provide an example schema or JSON fixture and instructions for generating a report locally. Specify exit behavior, determinism, supported formats, nonzero exit for invalid input, and how to interpret partial scan errors. If image metadata cannot be extracted using existing libraries, make one minimal dependency choice and explain it in the PR.

### Acceptance and verification

Run focused tests using small synthetic images and metadata fixtures: nested paths and stable ordering; duplicate bytes; opaque/alpha images; supported formats; corrupt/unsupported files; missing metadata; rename/change behavior; and no files outside the requested root. Verify the tool makes no network calls and writes output only to an explicitly supplied local destination. Run the admin repository's applicable checks and document results. Workflow files cannot be pushed by the agent GitHub App; ship any CI addition as a docs copy under admin `docs/ci-cd/` for Frank or Codex to apply, per that repository's ownership rule. Include exact commands and prerequisites in the README. No bulk production inventory or upload.

### Deliverable

One admin PR against master with the tool, manifest schema and examples, tests, and concise run instructions. (First delivered as hub PR #40, then moved with review corrections to beer-passport-admin PR #70; hub PR #40 closes unmerged.) Include a handoff that names assumptions and proposes the Figma-to-asset slot mapping needed for Batch 2. Do not wait for the entire redesign to finish.

## Batch 2 — Mapping contract and component specifications

**Can start in parallel with Batch 1 as a separate documentation-only effort.** Inspect the current Figma audit, Prisma schema, current API serialization, admin review, source image storage and permission patterns. Produce a role-by-role specification for beer detail, beer card, collection card/detail, and passport stamp:

- Exact target types and role compatibility; explicit beer → style → category → global → bundled fallback for each applicable role; theme fallback and decision on brewery precedence.
- Exact variant and placement fields: component slot, bounds/aspect ratio, fit/crop/focal point, foreground anchor/scale, safe areas, text and button overlays, supported sizes and alpha, and versioning. Provisional values must be labeled and linked to the current Figma frame; no frame IDs are permanent substitutes for a design contract.
- Propose asset identity, version/derivative, assignment, history, publication state, and collection stamp uniqueness constraints. Decide whether database uniqueness applies globally to stamp identities or only published assignments, and explain how legacy collections and explicit exceptions work.
- Specify API examples for app and admin preview, mapping-source attribution, old-client compatibility and deprecation, failure/fallback, pagination/batching, authorization, and rollback.
- Confirm how the new art-first direction supersedes TD-7; leave Frank's product choices explicit. Do not change app behavior or publish art.

**Acceptance:** one coherent design with sample inputs and resolved outputs for a beer override, style default, category default, generic fallback, collection scene/stamp, absent asset, and Night variant absence. Review the current app and admin API contracts and check against in-flight Figma work.

**Deliverable:** [Digital_Artwork_Mapping_Contract.md](Digital_Artwork_Mapping_Contract.md) (2026-12-11, proposed for Frank's review): roles and valid targets, per-role precedence with variant fallback, brewery-precedence recommendation, data model and stamp-uniqueness constraints, slot specifications traced to audit frames with provisional values labeled, admin preview requirements, worked examples with additive API shape, review workflows, and the TD-7 replacement proposal with Frank's decision list.

## Batch 3 — Canonical server data foundation

**Depends on reviewed Batch 2 contract.** From current server release/2.0, make a server PR into release/2.0 for the minimum additive Prisma schema and canonical migration supporting asset identities, versioned variants, role-specific assignments and auditable assignment history. Establish referential integrity, active/published uniqueness, role validation, concurrency semantics, soft retirement, and reversible assignment history. Decide on typed foreign keys or another integrity-preserving design; avoid polymorphic references without enforceable ownership.

Provide synthetic seeds/fixtures and migration/rollback instructions. Test constraints, concurrent assignment changes, existing user_badges and collection data preservation, and migration from a representative prior schema on disposable Postgres. Do not rewrite existing photo records or change current mobile resolver output in this batch. Coordinate the admin mirror/drift check in its own follow-up PR and document deploy ordering. Migration production execution and role grants are separate approvals.

## Batch 4 — Asset preparation and controlled publication

**Depends on Batch 3 plus confirmed storage/delivery choice.** Build a controlled ingest/publish path for owned masters and optimized, immutable derivatives. Validate decoded content, size limits, dimensions, alpha, orientation, hashes, role, version and provenance; preserve originals and support regeneration. Ensure asset preparation respects Batch 2 slot contracts. Include staging/approved/retired lifecycle, least-privilege access, audit records, version rollback, and safe cleanup. Define public CDN versus private signed delivery, URL expiry, caching, deletion and cost before implementation; verify actual AWS configuration and obtain approval for any infrastructure change.

Test with synthetic files, malformed inputs, duplicate hashes, processing failures, rollback, and object-store failures. Do not import the vault or deploy production infrastructure.

## Batch 5 — Admin asset library and assignment previews

**Depends on Batches 2–4.** In admin, provide an authenticated artwork library, review and publishing workflow, assignment editor, and on-site previews. Preserve existing read-only and writer-role boundaries and schema-mirror drift checks.

Required previews:
- Discover card and beer detail with separate scene and glass, brewery/style/facts and action overlays.
- Collection card and detail for both catalog and personal context.
- Passport stamp in sample locked and earned states, alongside other sample stamps.
- Standard/narrow viewport, long content, theme when available, fallback/loading/failure, and before/after changes.

Draft previews use the same role resolution and versioned slot contract as the planned mobile API, identify inherited or overridden values and the affected objects, and must not mutate published assignments, content, progress or awards. Use actual prepared derivatives. If React Native and web cannot share render code, maintain shared fixtures and screenshot comparisons; label preview approximations and verify representative examples in the mobile app.

Provide synthetic examples, tests for authorization, asset roles, invalid/missing mappings, preview isolation, impacted-object counts, rollback, and relevant admin UI/integration/CI checks. Do not require a simulator for routine admin previews.

## Batch 6 — Fast content approval integration

**Depends on Batch 5 and current catalog workflow review.** Show resolved approved scene/glass and inheritance on new beer candidates; allow one-step approval with defaults or a deliberate approved override. Preserve existing validation, duplicate checks, audit and concurrency rules. Permit generic fallback with a warning where a beer has no specific mapping.

For collections, require a valid designated scene and stamp under Frank's approved policy, preview catalog/personal/earned states, and prevent duplicate published stamp use according to the approved constraint. Bulk review must expose exceptions and per-item outcomes; no silently skipped failures or automatic publication of unapproved assets. Test conflicts, fallback, race conditions, unauthorized writes, partial batch failure and audit/rollback. Define legacy collection handling before rollout.

## Batch 7 — Consumer API and redesigned mobile integration

**Depends on contract review, server support, and stable Figma pilot slots.** Add additive, batched resolved artwork fields while preserving old clients. Define separate roles and immutable asset version references, fallback, caching and error behavior; distinguish artwork selection from server-owned badge/progress data.

In a mobile branch from current release/2.0, implement the pilot beer detail/card and one collection/stamp using the approved design. Include bundled generic fallback and sensible offline/loading behavior. Compare to admin preview and Figma; check narrow devices, system text scaling, missing art, accessibility labels, image failure, and native behavior. Keep changes behind a controlled rollout if the repository supports it. Do not publish an OTA or store build as part of the PR.

## Batch 8 — Curated rollout and operating procedures

**After Frank reviews the pilot:** plan a controlled import of approved vault assets and style/category/collection assignments using stable IDs and reviewed manifests. Generate before/after and impact reports, include duplicates/missing variants, verify coverage and budgets, and provide rollback. Coordinate server migration, admin roles, deployment, asset publication and mobile release in backward-compatible order. Obtain separate approval for production operations. Monitor image failures, fallback frequency, preview parity and storage/egress costs. Preserve legacy photo decisions and records until an explicit retention decision.

## First agent handoff

Implement **Batch 1 only**. Read this document and the companion plan in beer-passport-project, then inspect the admin repository's conventions and tooling. Start a fresh feature branch from current admin master and open a PR to master. The tool lives at `scripts/artwork-inventory/` in beer-passport-admin; do not place it in the hub. Deliver the local-only inventory scanner, manifest contract and synthetic tests described above. Work around missing metadata by recording unknowns; do not contact production, download the vault, import assets, edit Figma, make unrelated changes, or require final artwork decisions. Document test results, limitations, and the proposed next step. Frank reviews and merges.
