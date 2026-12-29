# DEC-009 — Heritage flat duotone artwork and approved avatar catalog

**Status:** ACCEPTED  
**Owner/date:** Frank, 2026-12-23

## Context

Earlier Heritage concepts mixed detailed engraved artwork, several illustration styles, and provisional Home/Passport layouts. Frank approved a simpler flat duotone system and the Home/Passport composition direction on 2026-12-23. Approved artwork is in Drive Digital Assets / Design Assets, in Avatars - Approved Duotone, UI Icons - Approved Duotone, and Hero and Visas - Approved Duotone. The avatar folder is [linked here](https://drive.google.com/drive/folders/1wzqdXY8XaP-1bagu2RghfzxwTuFKMDhK). The product plan and [flat duotone design standard](../product/redesign/Heritage_Flat_Duotone_Design_Standard.md) define implementation details.

## Decision

- Use flat, icon-like artwork throughout: bold solid shapes, thick rounded outlines, flat fills, and minimal detail. Do not use engraving, hatching, texture, or gradients. This supersedes earlier engraved and highly detailed art direction.
- People use the approved navy/gold Option B treatment, with thick rounded outlines, minimal facial features, and identity expressed through hat, hair, and beard silhouettes. Avoid full-color character art, mascot/chibi styling, and geometric emoji styling. Object icons use the same duotone language.
- Gold linework is Day `#9E6E18` and Night `#D5B06B`; earned gold and pour amber keep their established palette roles. Navy is `#142F44`, Day canvas `#FAF7F1`, and Night canvas `#081723`. Product code must use theme tokens rather than hard-coded colors.
- Every icon and avatar has Day and Night variants. Night art uses a cream outline and `#D5B06B` gold fills on navy. Do not use a cream-disc workaround.
- The ship carries the Home hero/brand moment; a paper plane and dotted flight path identify Passport; UI-01, a compass rose in a plain circle with no hop center, is the logo mark.
- Home and Passport follow the approved quiet, simple layouts recorded in the design standard. Home allows one playful moment at most. Passport uses collection progress and stamps for completed collections. The Dec 29 approval removes the empty next-stamp slot and keeps Tried and Likes accessible. No Favorites feature.
- Four tabs are Home, Discover, Updates, Passport. This is the Dec 23 product direction; it supersedes the Activity label approved earlier in DEC-006. Existing D1 navigation implementation used Activity, so a follow-up implementation change must be tracked and reviewed; this documentation decision does not claim that code has changed.
- Frank's approved curated avatar catalog has 13 IDs and is visually approved; no more avatar design is needed. Frank reports the Drive folder has 28 files: 26 masters, `avatar-catalog-manifest.json`, and the contact sheet. Local 256×256 Day/Night previews exist for all IDs but are absent from Drive. Frank's file-by-file local inspection found 1024×1024 transparent RGBA masters and full SHA-256 matches against the manifest; hash prefixes are recorded in the [design standard](../product/redesign/Heritage_Flat_Duotone_Design_Standard.md). Visual review passes. Eight measured variants exceed the strict 80% circle radius of 409.6 px and are not compliant. Frank approved preserving masters and fitting reproducible derivatives to the circle during ingestion; preview files remain local and shipped previews should derive from fitted derivatives. These decisions do not authorize ingestion. Frank confirms the artwork was created by Frank and Muse from Frank's prompts, with no third-party artwork, text, or marks, and approves its use in BeerPassport. This is owner-confirmed provenance/rights, not independent verification.
- Frank reports approved flat duotone assets in Drive: UI-01 compass rose in a plain circle with no hop center, UI-02 paper plane with dotted path, UI-03 Likes heart, UI-04 Badges medal, each with transparent 1024×1024 Day/Night masters fitted within the strict 80% safe circle, manifest and contact sheet. HERO-01 is a transparent 2048×1024 Day/Night Home ship hero, ship on the right with calm text space on the left. VISA-01 generic hop, VISA-02 airplane and VISA-03 empty slot are 768×1024 Day/Night perforated stamp assets with manifest and contact sheet. These assets close the ART-01 verified Home/Passport design gaps; no further avatar or Home/Passport icon design is needed. New package hash values are not recorded in this decision.
- Custom user uploads and external avatar URLs are out of scope. Artwork does not change user data, collection progress, or server-owned badge-earned state. Only server-confirmed earned badges appear as earned.
- Use optimized/downscaled artwork in the app, not full-size masters. Fraunces display text uses `fontFamilies.display`; actual font bundling must be verified.

## December 29 design approval

Frank approved Discover, Updates and Login concepts and the revised Passport stamps direction. Muse reports completed DC-01–04, UP-01 and LG-01–03 Day/Night packages; see the [design standard](../product/redesign/Heritage_Flat_Duotone_Design_Standard.md) for exact Drive handoffs, implementation guardrails and asset validation. VISA-03 remains a saved asset but is superseded for Passport. Concept data and notification examples require real supported data. Google/Apple marks must use official provider assets. Location tracking and custom avatars remain out of scope. The existing ART-07 fitted-derivative approval stands; actual ingestion remains separate.

## December 29 remaining screen approvals

Frank reports approval of Beer Detail/mark-tried, Collections, Friends/Search/Profiles, Account/onboarding, Brewery/Category and Shared states. Muse reports complete packages with BD-01–05, SO-01, AC-01–05, SS-01–03 and reuse-only Collections/Brewery/Category handoffs. See the [design standard](../product/redesign/Heritage_Flat_Duotone_Design_Standard.md) for source links and guardrails. Every beer artwork slot resolves an approved product image, then owned category/style artwork, then bundled AV-10 fallback; fixed aspect ratio and contain-fit preserve layout. Existing server state, privacy, four-tab navigation and owner approval requirements remain authoritative. The avatar picker uses the D7 curated catalog contract when available; no custom uploads. Dispatch, ingestion and production activation are separate decisions.

## Rationale and consequences

One illustration system makes people, objects, screens, and theme variants read as a coherent product. The visual catalog is designed; it still needs technical validation, ingestion, authorization-controlled publication, and app integration as separate stages. Do not create a duplicate avatar-design task. The generic visa remains the display fallback for all badges until per-collection art is assigned; fallback art never grants earned status.

## Affected work and approval gates

Hub maintains this decision and design standard. Muse may create new assets only for verified gaps and must follow this decision. ART-01 coverage is complete against the approved Home/Passport matrix; the approved UI icon, hero and visa packages close its recorded gaps. Admin/Server own manifest validation, artwork ingestion, and authorized publication. Mobile owns rendering and avatar selection/clear. Frank approves materially new or changed art, accepts rights/provenance before asset completion, and retains product, architecture, security, merge, and production authority. Production storage activation, bucket/IAM changes, production database grants, deployment, and added spend require separate approval.

## Evidence

- Frank's approved design brief and dated approval: 2026-12-23.
- [Drive avatar catalog folder](https://drive.google.com/drive/folders/1wzqdXY8XaP-1bagu2RghfzxwTuFKMDhK).
- [Merged Admin #70 scanner and manifest contract](https://github.com/FrankPizz10/beer-passport-admin/pull/70); [open Server #82 foundation](https://github.com/FrankPizz10/beer-passport-server/pull/82) and [open Admin #71 schema mirror](https://github.com/FrankPizz10/beer-passport-admin/pull/71) remain distinct work.
- [DEC-006](../LAUNCH_DECISIONS.md) and the [Heritage 2.0 implementation plan](../product/redesign/Heritage_2.0_Implementation_Plan.md).

