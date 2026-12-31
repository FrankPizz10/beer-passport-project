# Beer artwork defaults and assignment plan

The [consolidated catalog and artwork plan](catalog-artwork-review/README.md) supplements this plan with catalog reconciliation, mapping validation and rollout steps.

## Objective

Every active beer should resolve a background (`scene`) and vessel (`glassware`) independently, including beers with missing classification. Use a small set of reviewed defaults with explicit exceptions. Preserve the limited P3 import of avatars, hero and visas. Beer artwork is a separate import wave.

## Code readiness

The Server staging resolver in `src/Artwork/resolver.ts` already supports beer → style → category → global → bundled fallback independently for each role. `src/Artwork/catalog.ts` loads the beer's stored style and category IDs. Brewery scenes apply to brewery surfaces; they do not flow to beer detail. The existing assignment API supports beer/style/category scene and glassware, brewery scene, and global defaults. Admin's `src/pages/ArtworkAssignments.tsx` supports asset-first draft creation, preview and explicit publication. The Mobile `components/BeerArtwork.tsx` still uses bundled art, so P6/P7 must consume the resolved data before users see catalog assignments.

The architecture supports the proposed assignment hierarchy. Complete end-to-end coverage still requires published global defaults, approved beer art, catalog mapping and mobile integration. No actual beer artwork has been published as part of this audit. Current worktree branches can differ from staging. This review checked the live Server staging resolver and local source for the other components. Recheck integration heads before implementation.

### Readiness work

1. Server: verify through the normal catalog endpoint and batch resolver that scene and glassware resolve independently at every level, including missing style/category, withdrawn overrides, missing theme, transparent glassware and signed URL failures. Existing tests in `test/Artwork/` cover much of this. Add only missing regression cases. Check archived catalog exclusion and legacy response compatibility.
2. Admin: use the existing draft/publish/current/rollback APIs for pilot assignments. For full-catalog work, add a read-only coverage report and a reviewed batch execution path only if the existing asset-first UI proves too slow. Show direct versus inherited source, both roles, version and missing coverage. Use server resolution for effective coverage. Guard each publication with `expectedCurrentId`; surface conflicts and re-review. Never auto-publish on import. Keep the existing owner-only write boundary.
3. Mobile: P6/P7 must consume `scene` and `foreground` from the canonical composition, support appearance and signed URL refresh, reserve bounds and fall back offline. Verify native scenes and vessels at card/detail widths in both themes. The bundled `BeerArtwork` is the safe fallback until this ships.
4. Validate actual coverage after publishing both `global.scene.default` and `global.glassware.default`. Confirm the chosen assets are approved for those uses. Global scene and glassware are separate assignments and need their own reviewed policies. A successful read with bundled fallback is not managed coverage. Track both counts separately.

## Recommended assignment hierarchy

| Level | Scene | Glassware |
| --- | --- | --- |
| Beer | Specific, reviewed visual identity when appropriate | Known package/serving vessel or deliberate exception |
| Style | Distinct visual theme where style meaningfully suggests one | Primary default for styles, e.g. a craft IPA glass for eligible IPA styles |
| Category | Broad visual context if style has no scene | Broad vessel default when style is absent or unassigned |
| Global | One neutral approved scene for all remaining beers | One neutral approved pint or other broadly suitable vessel |
| Bundled | Safe offline/no-publication fallback | Safe offline/no-publication fallback |

Keep brewery art on brewery pages. For a beer with a strong brewery identity, propose an explicit beer scene override with evidence. A future brewery inheritance level needs Frank's decision about precedence and scope, because it could override style/category choices across an entire brewery. Avoid assigning all brewery beers automatically from the brewery name.

Coors Banquet can be a proposed beer-level western scene and can foreground when the catalog/package evidence supports it. The vault's Canyon Cantina or Rodeo scenes and Standard 12 oz can are candidates to inspect, subject to actual visual, rights and packaging review. An IPA glass is a style default where appropriate, with exceptions for cans or other verified packaging. Generic labels and ambiguous records should inherit broader defaults. Never infer packaging solely from style or brand.

## Muse assignment

### A. Inventory and visual review

Read `Digital_Artwork_Mapping_Contract.md`, the Heritage design standard, P2 ledger and merged Admin policy tools. Inspect the Drive [background scenes](https://drive.google.com/drive/folders/1p1NOplA5rdKzJadiUG-sNs_0vDqNMVyj) and [glassware set](https://drive.google.com/drive/folders/1z7YRbO76g3m8qcq835MDnK1NyRl2GMJk). The vault contains historical candidates such as Canyon Cantina, Rodeo, Plains Farm, Bayou, Beach and Forest Lake, plus Craft IPA Glass, Standard Pint, Pilsner, Weizen, Stein and several cans. Names are discovery clues. Inspect actual images, paired variants, manifests, dimensions, transparency, rights and owner approval. Exclude full sheets and incomplete pairs. Classify each as approved for this wave, needs review, source-only or blocked. Older art may predate DEC-009. Record exact Drive IDs and hashes and flag mismatched visual direction.

### B. Read catalog context

Use authorized local catalog read APIs or an existing approved read-only export. Capture stable beer ID, name, brewery ID/name, style ID/name, category ID/name, known package/serving format and evidence. Inspect actual schema for whether packaging is recorded. Distinguish missing data from confirmed facts. Read styles/categories and current assignments by ID. If catalog data is unavailable, produce a clearly labeled sample and leave final mappings pending. Keep private user data out of the ledger.

### C. Propose defaults

1. Review one neutral scene and one neutral glassware asset for global defaults. Mark them for explicit approval.
2. Map each category to zero or one scene and glassware default independently. Prefer inherited defaults where no meaningful distinction exists.
3. Map styles to useful glassware defaults and selective scenes. Review the actual style names and avoid over-specific claims about serving vessels.
4. Propose beer overrides only for verified contextual exceptions. A scene and vessel can come from different levels. Preserve existing assignments and flag conflicts.
5. Map brewery scene separately to brewery pages. Map collection scene separately when evidence supports it. Collection stamps follow their unique designation policy.
6. Produce representative visual pairings in Day/Night at 320 and 390 logical points. Inspect focal crop, foreground contrast, text clearance and transparent edges. Capture uncertain pairings for Frank.

### D. Produce a review ledger

Use a version-controlled, reviewable mapping of stable target IDs to artwork identity and role. Use existing P2 policy tooling for the actual source manifests. Keep generated catalog snapshots and image previews local. Record target type/ID, catalog label and context, role, asset identity and approved version, source evidence, intended precedence, rationale, confidence, reviewer/status and expected current assignment ID. Include unresolved targets and reasons. Identify inferred suggestions explicitly.

Example rows below are proposals only. Resolve real IDs before preparing any publication.

| Target | Role | Proposed asset | Reason |
| --- | --- | --- | --- |
| global `global.scene.default` | scene | neutral lighthouse coast | Broad fallback after approval |
| global `global.glassware.default` | glassware | standard pint | Broad fallback after approval |
| style IPA | glassware | craft IPA glass | Style default where supported |
| beer Coors Banquet | scene | canyon cantina or rodeo | Western identity, visual review needed |
| beer Coors Banquet | glassware | standard can | Confirm package evidence |

### E. Validate and hand off

Run a dry-run coverage calculation using canonical resolver precedence. Report total active beers, managed scene and glassware coverage separately, inherited versus direct counts, missing classification, unresolved assets, conflicts and proposed changes. Include examples with style/category/global inheritance and mixed sources. Validate role compatibility and version eligibility, both theme variants or supported transparent glassware, rights and hashes. Verify no target is identified solely by name.

Return the reviewed mapping proposal, visual contact sheet locally, unresolved decisions and proposed publication order. Frank approves the asset selection and mapping before import or publication. After approval, ingest through the existing policy workflow, publish globals first, then category/style defaults, then explicit beer and brewery assignments. Use current assignment lookups and expected-current IDs, audit each action, stop on conflicts, and rerun coverage. Roll back using existing lifecycle endpoints. No direct SQL writes or automatic publication of suggestions.

## Acceptance

- Every active beer resolves both roles, with managed coverage and bundled fallback counts reported separately.
- All published mappings have approved source evidence and stable IDs.
- Style/category defaults and beer overrides resolve independently and predictably.
- Admin can inspect direct and inherited sources, preview, replace and withdraw assignments.
- Mobile displays the canonical composition in Day/Night after P6/P7 integration.
- Existing photos, user progress, earned state and privacy remain intact.
- No production or AWS changes. Local ingestion and publication require the existing owner approval process.
