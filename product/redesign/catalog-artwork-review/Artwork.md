# Artwork tasks | supplement to Muse’s Beer artwork defaults and assignment plan

Keep Muse’s independent role hierarchy and visual review. Add catalog reconciliation, reusable mapping validation and failure reporting. Do not join the beer wave to P3. Start with Hub product/redesign/{Digital_Artwork_Mapping_Contract,P2_Artwork_Policy_Kit,Heritage_Artwork_Completion_Roadmap}.md as relevant, DEC-009 and the flat duotone standard.

## M1 · Muse can start now, read-only
[Vault](https://drive.google.com/drive/folders/1-0qa_qGt72xY0CJYYKQhFpH_uNdSdaKA) had 26 direct items. [Scenes](https://drive.google.com/drive/folders/1p1NOplA5rdKzJadiUG-sNs_0vDqNMVyj) had 105 files, 34 named scene pairs, two banner pairs and 33 sheets. [Glassware](https://drive.google.com/drive/folders/1z7YRbO76g3m8qcq835MDnK1NyRl2GMJk) had 36 files, 32 singles and four sheets. Beer Detail Approved Duotone has five paired interface icons and supporting files. Brewery Category Approved Duotone has two documents. Neither listing establishes approved dynamic entity assets.

1. Start from [drive-inventory.csv](drive-inventory.csv). IDs and sizes from Drive metadata, pairings from filenames only. Re-list for drift. Exclude sheets, keep banners separate. Lighthouse Coast is a banner. Check crop before considering a global scene. Review neutral scene options, Standard Pint, Craft IPA Glass and one brewery scene first. Defer package-specific cans. Do not infer any association from names.
2. Inspect bytes and both themes at actual size. Record Drive ID, source URL, full SHA-256, dimensions, color/alpha and visible transparent edges, family, provenance, owner approval and intended use. Reject inconsistent pairs, busy engraved art, text/marks without approval and duplicate identities. A single vessel is eligible only if an approved transparent variant works against both themes. Request replacement flat duotone masters for gaps. Classify approved-for-wave, needs-review, source-only or blocked.
3. Use Admin staging scripts/artwork-inventory/artwork_inventory.py, policy_prep.py and check-server-policy-contract.cjs per P2 against the actual Server head. Scanner metadata alone cannot prove usable alpha. Keep the original 17 identities and 34 masters unchanged. Separate new registry inputs, verify existing pins are retained on integration. Three-part global assignment keys are distinct from derivative slots. Keep bytes, previews and generated scans local.
4. Return a local Day/Night contact sheet at 320 and 390 logical points showing crop, contrast, edge quality and text clearance, a small shortlist and gap list. No live target mapping until C0. No imports or assignments.

## M2 · Map reusable assets after C0
P2 policy_prep.py validate_assignments requires each asset identity exactly once and only handles library-only, avatar or recognized global targets. Keep it for wave one. Add a separate typed mapping ledger validator for entity proposals. Reuse the source policy and Server compatibility rules. Do not duplicate asset identities to satisfy the validator.

- One row per environment + target type + stable ID or global slot + role. Fields include snapshot digest, display label, stored style/category IDs, asset identity, source policy digest, desired version, evidence, rationale, confidence, reviewer/status, expectedCurrentId, inherited source before/after and affected count. Pre-ingest proposals can reference a source digest. Require actual eligible asset and version IDs plus renewed review before publication. Keep signed URLs and private exports out of Git.
- Validate target exists and is active, role allowed, version approved, no conflicting rows or stale assignments. Reuse one asset across compatible targets. For candidate exceptions carry source key until the committed import report yields the real ID. Revalidate labels and classification against that environment. Recompute impact after every catalog or policy change.
- Beer → style → stored category → global → bundled independently for scene and glassware. Start global.scene.default and global.glassware.default, then selective category scenes and style vessels, then rare overrides. Skip redundant pins that equal inheritance unless deliberate. Flag missing, Other and inconsistent classifications. Do not change resolver precedence to repair bad data. Brewery scenes stay on breweries. Collections retain separate stamp designation rules.
- Server beers has no explicit package field. A barcode, brand or style alone cannot establish a can size. Coors Banquet and a western scene remain examples only. Require contextual evidence for the scene and specific package evidence for any vessel claim. Avoid one package-specific pin when a beer represents multiple formats.

## A1 · Server coverage and P4 Admin
Read Server src/Artwork/{catalog,resolver,ingestion}.ts, src/Routes/catalogArtwork.ts and test/Artwork. Admin src/pages/ArtworkAssignments.tsx, src/api/artwork.ts and composition preview. Extend existing P4 target search and usage views. Begin with a local read-only report using bounded batches. Add an API only for a proven gap.

- Use real resolveArtworkBatch and a disposable proposal overlay or isolated fixture, same target relationships and policy eligibility. Test normal catalog responses and dedicated /artwork/:type/:id. Never persist preview pins. Record revision and fingerprint, restart on drift. Count nonarchived beers once per theme, break out discontinued separately. For each role report direct, style, category, global, bundled and unavailable. Show both-managed intersection, missing classifications, sibling-theme substitutions and before/after affected IDs. Reconcile each role total to population. Keep projected and observed results distinct.
- Resolver tries requested theme, then transparent for glassware, then sibling theme. A sibling substitution is degraded. A signer rejection can reject the whole batch, catalogArtwork catches and returns undefined, dedicated route returns 503. Count failed batches explicitly. Test one failed derivative among good rows and preserve legacy reads. Add bounded failure diagnostics without signed URLs. Treat isolation of failures as a targeted follow-up if regression reproduced.
- Test mixed inheritance, null/archived IDs, withdrawal and rollback, missing variants, version drift and denied writes. Show direct vs inherited assignments, source, version, override impact and reset. Use manual existing UI for pilot. Add resumable batch execution only if measured effort warrants it.

## M3 · Separate owner-approved local pilot
Wait for P3 owner’s handoff. P3 is 13 avatars, hero and three visas, with VISA-02/03 library-only per P2. Do not repurpose the hero. Frank reviews sources, dimensions and mapping, then separately authorizes local registration/ingestion and publication. Ingest through existing private storage, verify masters and derivative hashes, publish neither automatically. Use isolated local data.

Preview both globals, one style vessel, one category scene, mixed inheritance and one brewery. Publish approved globals first, then narrower defaults and supported exceptions. Re-read current direct pin before every mutation, pass expectedCurrentId including explicit null on first publication. Stop on conflict, log prior/current IDs and re-review. Reconcile partial success before retry. Roll back in reverse using guarded rollback or withdrawal, rerun coverage. Require both managed roles for every active beer in both themes for full managed acceptance. Offline fallback remains mandatory.

## Mobile P6/P7, P9 and P10
Mobile components/BeerArtwork.tsx still defaults to bundled av10. P6 should decode canonical scene and foreground through the typed client, preserve geometry, cache by theme/revision/version and refresh expiring URLs once (Server signs for 300 seconds). Handle absent responses, offline and account changes. P7 test detail, cards, search, collections, profile/social and brewery consumers, avoid per-card requests. Compare Admin and native at 320/390 in both themes under Hub native policy. Preserve P5 collection and avatar gates, P8 and D8/P10 earned-state, accessibility and privacy checks.

P9 after P4 and Frank’s in-flight decision. Inventory GuidedImagePanel, DiscoveryImageReviewPanel, image-only intents, fetch/approval endpoints, direct upload paths and operator scripts. Retire new photo actions in UI and enforce the freeze at write boundaries. Keep BeverageImagesPage as historical provenance, old URLs and installed-client reads working. Existing catalog/image-queue already redirects to discovery review. Do not redirect the entire review queue away from entity work. Test legacy manifests, read-only access, denied writes and reversible freeze. Never delete historical objects or convert photos to artwork.

## A2 · Scene-owned foreground placement

Proposed Server contract improvement following the Lighthouse and Forest Lake
visual pilots. The provisional detail composition uses a left-aligned glass at
60% of hero height. Frank reviews actual assets before publication. Preserve
independent scene and glassware identity, versions and assignments.

1. Server owns placement resolution in `src/Artwork/composition.ts`. Extend the
   scene placement schema and Admin validation to express a preferred
   foreground anchor (bottom-left, bottom-center or bottom-right) and bounded
   scale. Resolve the published scene preference for eligible surfaces.
   Existing explicit glassware placement overrides take precedence for
   compatibility. Preserve existing surface defaults when no scene preference
   exists. Keep card/text-safe layouts and narrow-screen rules authoritative.
2. Add bottom-right geometry to shared placement functions and wire the
   canonical composition response and Admin previews. Keep focal point and
   scene crop independent of vessel placement. Start pilot detail previews at
   60% height with bottom inset. Record placement on scene assignments with
   versioned validation and audit through existing lifecycle APIs.
3. Test scene changes with multiple vessels, missing scenes, legacy glassware
   overrides, size bounds, clipping, Day/Night parity and compact widths.
   Preserve old response compatibility and bundled fallbacks. Compare Admin
   and native output at 320 and 390 points.
4. Mobile consumes the updated composition in P6/P7 with compatibility for
   older responses. A1 coverage and AG1c explanations include effective
   placement and its source where supported. Verify browser and native
   previews before approving wider scene assignments.

Dispatch a focused Server PR and coordinate the Admin preview and mobile
changes. No automatic publication or bulk rewriting of existing assignments.
