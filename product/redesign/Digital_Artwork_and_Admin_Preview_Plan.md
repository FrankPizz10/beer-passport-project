# Digital Artwork, Content Review, and Admin Preview Plan

> **Authority update (2026-12-23):** Managed artwork is approved for the BeerPassport 2.0 public relaunch. The earlier proposed/approval-pending language below is historical. Follow [DEC-007](../../LAUNCH_DECISIONS.md#dec-007--managed-heritage-artwork-for-public-relaunch) and the [authoritative Heritage 2.0 plan](Heritage_2.0_Implementation_Plan.md). Production activation and infrastructure/permission changes remain separately authorized.

**Status:** Planning proposal for Frank's review, 2026-12-11. No schema, production data, app, admin, storage, or deployment changes are authorized by this document.

## Purpose and direction

Use the project's owned digital artwork as the primary visual language for the Heritage redesign. Speed up approval of new catalog content by automatically applying reviewed defaults, while allowing administrators to preview and adjust artwork in context. Every collection should have its own scene and unique passport stamp.

Sources: [Digital art vault](https://drive.google.com/drive/folders/1-0qa_qGt72xY0CJYYKQhFpH_uNdSdaKA), [Heritage primary flow reference](https://drive.google.com/file/d/1Js4UGtHl98YK26cx-K8OJVAW_kIzuBr9/view), and [Heritage prototype audit](Heritage_Prototype_Audit_and_Spec.md). The vault includes backgrounds, glassware, stamps, passport art, icons, source sheets, and Day/Night variants; a complete inventory remains to be done. Frank states the custom art is owned; record provenance and permission basis for each published master.

**Decision alignment:** The existing TD-7 and redesign plan put approved product photography ahead of original category artwork. Frank's stated direction is to use owned digital artwork instead. This document proposes the revised precedence below; update the durable decision and dependent docs when the detailed design is approved. Preserve historical third-party-image records and review events; remove public sourcing from the normal future content approval path, subject to migration design.

## Existing foundation and limits

- The server Prisma schema has beers linked to styles, categories, and breweries; collections link to beers; user_badges link to collections and hold earned/progress information. A separate badge-definition model was not identified in the inspected schema.
- beverage_images and image_review_events associate image candidates and approval history with individual beers. The discovery resolver currently chooses the earliest approved beer image, falls back to an empty category illustration map, then initials. A shared art library and role-specific assignments do not exist in this resolver.
- Admin contains image review and append-only decision patterns, and private S3 presigning for its existing image workflow. Confirm current deployment, permissions, and mobile delivery independently before choosing a delivery design.
- The approved hosting decision calls for S3 + CloudFront; the project targets approximately $0–15/month where practical. Verify actual deployment and incremental cost before selecting storage, transformations, and delivery.
- Confirm current source branches, deployed schema, contracts, and any changes since this planning pass before implementation. These observations do not establish live production behavior.

## Art library and data mapping

Register a reusable artwork identity independently of any beer. Each asset records a stable ID, role, title, master/provenance, status, dimensions, aspect ratio, alpha/transparency, derivatives, version, relevant Day/Night variants, and intended uses. Proposed roles include scene, beer foreground/glassware, collection scene, collection stamp, passport, icon, and screen artwork. Do not represent source sheets as production-ready individual assets without separation and review.

Use explicit assignments by stable database ID and artwork role:

| Target | Proposed assignments |
| --- | --- |
| Beer | Optional foreground and scene overrides. |
| Style | Default glassware and optional scene. |
| Category | Broader foreground and scene defaults. |
| Brewery | Optional artwork for brewery surfaces; include in beer-scene precedence only after an explicit decision. |
| Collection | Curated scene or cover and one designated collection stamp. |
| App component | Global screen art and fallback assets. |

Resolve foreground and background separately: published beer override → style default → category default → global role default → bundled fallback. Specify an explicit hierarchy for each other role. Use stable IDs, not filenames or labels. Show the selected assignment and inheritance reason in admin. Do not infer geographical, style, or brewery associations from names. Theme fallback must be deliberate; do not assume Day art is suitable for Night.

Collection stamps are associated with the collection, with variants under the same stamp identity. Proposed policy: require an exclusive stamp identity for each published collection; validate conflicts and define how exceptions or legacy collections are handled before implementation. The existing server remains authoritative for earned status, progress, and collection membership: publishing or changing artwork must never award, revoke, or recalculate badges.

Design the schema with referential integrity, role-compatible assignments, a single effective published assignment per target/role, versioned changes, and concurrency handling. Decide whether existing beverage_images should remain a separate historical source or be migrated; do not repurpose its per-beer photo workflow without a compatibility plan.

## Asset preparation and component contracts

The visual reference combines a scene and a foreground glass on beer detail, smaller illustrations on Discover, and stamps in Passport. Prepare artwork for actual layouts, including overlays:

- Define each component slot's aspect ratio, frame bounds, safe areas, crop/fit policy, focal point, background and foreground anchors, scale, layering, text/button/navigation clearance, and responsive behavior.
- Produce component-specific derivatives for beer detail, list cards, collection cards/detail, and stamps. Record dimensions, format, alpha, output size, and content hash; preserve original masters.
- Check transparency and edges against the intended background. The current Standard Pint is opaque; compare a transparent cutout and a matched matte with the outlined pilot before Frank selects a treatment.
- Define Day/Night variants and explicit fallback behavior. Day pilot asset treatments remain proposals until reviewed. Preserve accessible text and contrast when overlays or artwork change.
- Record the exact artwork version, placement metadata, source, and Figma/component reference for each approved slot. Never bake user-specific progress or earned state into shared artwork.

## Admin: rapid content review

Separate **artwork approval** from **content approval**. Existing content review, matching, duplicate detection, and corrections remain in place.

### Artwork approval

Import or upload an owned master into a private staging area; validate role, content type, dimensions, size, transparency, provenance, and derivatives. Review the resulting contextual previews, approve the version for use, and publish with an audit trail. A new version requires review and impact visibility. Show all current assignments and allow a safe rollback. No unapproved master or draft becomes a published app asset.

### Beer and brewery approval

For each candidate, show its existing content validation and duplicate/match evidence. Resolve the approved glass and scene from the proposed style/category and show why each was selected. Allow the reviewer to accept defaults in the normal content approval action or choose a role-compatible approved override. For missing style/category art, use a deliberate generic fallback and show a warning; a beer should not be blocked solely by the lack of a custom image.

### Collection approval

Review collection metadata, membership, scene/cover, and its designated unique stamp together. Show a preview of the collection and a sample earned stamp. Recommended publication gate: a collection requires a valid scene and exclusive stamp or an explicitly authorized exception. Define treatment of existing published collections in the migration plan; do not disrupt live records. Preview sample progress must not grant a badge.

### Batch review

Provide a compact queue showing candidate status, inherited defaults, duplicate/match indicators, artwork readiness, and exceptions. Allow safe bulk approval only for candidates passing existing content validation and artwork rules; route conflicts, missing required collection artwork, and override requests to focused review. Define atomicity, per-item results, concurrency and retry behavior so a partial batch cannot silently approve incorrect items.

## On-site previews in beerpassport-admin

Provide a responsive, clearly labeled **approximation** of the redesigned mobile components directly in admin, with no simulator required. The previews are decision aids; real-device verification remains necessary.

| Preview | Required content and states |
| --- | --- |
| Discover beer card | Candidate beer name, brewery/style, resolved foreground and relevant scene; inherited versus override indicator; missing-art fallback. |
| Beer detail | Scene background, glass foreground, beer name, brewery, style/ABV, text and action placements; preview narrow and standard device widths, with long names/descriptions. |
| Collection card and detail | Collection name/description, scene, representative membership and a clearly labeled sample progress state; compare catalog and personal views. |
| Passport badge | Collection's stamp in locked/unearned and earned sample presentations; preview with adjacent stamps to assess uniqueness and legibility. Previewing earned state changes no user data. |
| Optional global artwork | Home/recovery/splash or other screen slots when assigned to those components. |

Requirements for all previews:

1. Render real prepared derivatives, role-specific placement metadata, and the same resolution precedence intended for the mobile API. Show the exact draft candidate and inheritance source, theme, asset version, and fallback state.
2. Support before/after comparison of an unpublished change, and show the count and representative examples of affected objects for shared default changes.
3. Provide useful loading, missing, invalid, and failed-image states; allow Day and available Night variants without implying Night is approved.
4. Prefer shared design tokens and a versioned component/placement contract where feasible. If admin and React Native cannot share rendering code, maintain contract fixtures and representative visual comparisons. Label approximation limits and check key examples on an actual mobile build.
5. Previews must never mutate production assignments, content, user progress, or badges. Draft and published data must be distinguishable; only authorized roles may publish.
6. Surface long text, small screens, text scaling, contrast, and crop issues in review. Do not present desktop preview as proof of native accessibility or device behavior.

## Storage, publishing, and API transition

Keep Drive as the design-master source. Preserve masters privately in application-controlled storage and publish immutable, versioned derivatives with checksums and rollback references. Define image processing limits, supported formats, alpha handling, and a way to regenerate derivatives. The mobile app should use prepared app-owned assets and include a small offline/failure fallback set.

Compare signed private delivery against CDN delivery of approved derivatives, including cache lifetime, URL expiry and refresh, invalidation, storage/egress cost, access policy, and the existing AWS configuration. Confirm the actual deployment before selecting. No routine admin action should require manual SQL.

API changes should be additive and versioned or otherwise backward compatible. Specify the resolved scene and foreground separately, variant, version, placement metadata or placement-contract version, and fallback. Keep old clients functional; preserve the existing image fields and behavior until a measured migration and deprecation plan is approved. Handle absent/malformed/deleted/retired art, failed processing, concurrent assignment changes, and batch queries without per-card request explosions.

For agent-ready milestones and the first implementation handoff, see [Digital Artwork Implementation Batches](Digital_Artwork_Implementation_Batches.md).

## Work sequence and acceptance

1. **Inventory and placement specification:** inventory all vault folders with source IDs, dimensions, transparency, sheet/individual status, Day/Night pairs, ownership/permission records, and proposed role. Map Figma components to image slots, safe areas, overlay clearances, and fallbacks. Produce a reviewed candidate list, not an automatic production import.
2. **Review workflow and contract:** trace current admin content and image workflows and deployed API/schema. Specify content versus artwork review, admin preview mockups, role permissions, assignment constraints, versioning, publishing, audit, rollback, legacy-photo handling, and compatibility. Reconcile TD-7 with Frank's direction.
3. **Pilot specification and later implementation:** select a few beers across multiple styles, one beer override, category/global fallbacks, and one collection with scene and unique stamp. Specify a style-default replacement and rollback, previews, permission checks, content approval, old-client behavior, and failed-image handling.
4. **Verify pilot:** compare admin previews to redesigned mobile components at representative widths, long text, overlays, loading and fallback states. Verify API resolution, batch performance, audit events, concurrent edits, image processing, rollback, old clients, and that artwork changes do not modify user progress or awards. Device accessibility and native behavior require separate checks.
5. **Expand by approved batches:** add style/category defaults, collection scenes/stamps, and selected overrides. Monitor missing mappings, preview discrepancies, image failures, delivery costs, and rollback readiness. Plan Night only after its design is approved.

Coordinate mobile work through a fresh branch from current origin/release/2.0 and a PR into release/2.0. Follow each server, admin, and hub repository's own branch/base policy. Deployments, data migrations, production settings, and merges require their normal separate authorization.

## Decisions for Frank

- Confirm the proposed art-first TD-7 replacement and handling of historical approved photos.
- Confirm collection publication gates and whether stamp reuse is ever permitted.
- Choose the pint cutout/matte treatment after contextual preview.
- Decide whether brewery artwork influences beer-detail background precedence.
- Approve the Day visual treatment and later decide Night direction.
- Review delivery/cost and initial content migration after environment evidence is gathered.

## Handoff

This document is a plan only. No assets were imported, mappings created, tests run, services deployed, or production settings changed. Next: complete the vault inventory and design an admin preview and assignment specification in a separate, reviewable work package.
