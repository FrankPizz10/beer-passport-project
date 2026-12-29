# Heritage flat duotone design standard

**Status:** CTO-approved 2026-12-23; updated for 2026-12-29 approvals. This is the durable visual preference record for new Heritage design and artwork work. Follow [DEC-009](../../decisions/009-heritage-flat-duotone-artwork-and-avatars.md), [DEC-006/007](../../LAUNCH_DECISIONS.md), and the [Heritage 2.0 implementation plan](Heritage_2.0_Implementation_Plan.md).

## Illustration system

- Flat icon-like art: bold solid shapes, thick rounded outlines, flat fills, minimal detail.
- No engraving, hatching, texture, or gradients. Earlier detailed/engraved concepts are superseded.
- People use navy/gold duotone Option B: minimal faces and recognizable hat, hair, or beard silhouettes. Object icons share this style. Avoid full-color character art, mascot/chibi, and geometric emoji styles.
- Day/Night variants are required for every icon/avatar. Night art uses cream outlines and gold fills on navy; do not add a cream disc behind icons.
- All product colors come from semantic theme tokens. Recorded values: navy `#142F44`, Day canvas `#FAF7F1`, Night canvas `#081723`, Day gold linework `#9E6E18`, Night gold linework `#D5B06B`. Earned gold and pour amber keep their existing palette roles.

## Home

Quiet layout; ship and compass carry the brand; allow one playful moment maximum.

- Header: flat compass rose, serif “Beer Passport” wordmark, accessible profile button.
- Hero: “Welcome back”; “Explore new beers and build your personal beer passport.”; flat duotone ship at right with simple waves.
- Tried / Likes / Badges stats separated by thin lines and small flat icons.
- “Pick up where you left off” card with collection name, thin gold progress bar, and percentage.

## Passport

- Flat paper plane with dotted loop path beside serif “My passport”; compass remains the logo mark.
- Clean collection rows with thin gold progress and percentages; mute not-started collections.
- Passport stamps celebrate completed collections with rectangular perforated artwork and collection-name labels. Retain the dotted flight-path accent and omit the empty next-stamp slot. Keep Tried and Likes accessible.
- Generic visa art is the fallback for every badge until per-collection art is assigned. Show an item as earned only when server-confirmed.
- Preserve the approved Passport layout reference while restyling its artwork flat duotone. No Favorites feature.

## Approved Home and Passport artwork packages

Frank reports these approved packages in Drive under Digital Assets / Design Assets, dated 2026-12-23. R0 verified folder listings and the remaining screen handoffs; image bytes and hashes still require validation during integration. Provenance is owner-confirmed for Muse-generated artwork: Frank and Muse created it from Frank's prompts, no third-party art/text/marks were used, and Frank approves BeerPassport use.

Sources: [UI icons](https://drive.google.com/drive/folders/1PjcP09vyZr5pX7FiVjGDL5hy2qZrZFD8) and [Hero and Visas](https://drive.google.com/drive/folders/1xXkzjny0lngpT9rQ8xgZDCi_w8ROQzbq).

| Asset | Approved contents | Intended use |
|---|---|---|
| UI Icons - Approved Duotone: UI-01 | Compass rose in a plain circle/logo; hop center removed per Frank; Day/Night transparent 1024×1024 masters fitted within strict 80% safe circle; manifest and contact sheet | Home logo mark |
| UI Icons - Approved Duotone: UI-02 | Paper plane with dotted path; Day/Night transparent 1024×1024 masters fitted within strict 80% safe circle; manifest and contact sheet | Passport header/accent |
| UI Icons - Approved Duotone: UI-03 | Heart; same icon package specifications | Likes statistic |
| UI Icons - Approved Duotone: UI-04 | Medal; same icon package specifications | Badges statistic |
| HERO-01 | Transparent 2048×1024 Day/Night ship hero; ship right, calm text space left | Home hero |
| VISA-01 | Generic hop perforated visa, 768×1024 Day/Night | Generic visa fallback for all badges until per-collection art is assigned |
| VISA-02 | Airplane perforated visa, 768×1024 Day/Night | Approved visa asset for later designated use |
| VISA-03 | Empty-slot perforated visa, 768×1024 Day/Night | Archived asset; omitted from Passport per Dec 29 decision |

Hero and Visas package includes a manifest and contact sheet. AV-10 glass is the Tried statistic source; prepare a fitted derivative rather than creating a separate glass icon. Use VISA-01 as the generic stamp fallback; retain VISA-03 in the library without displaying an empty slot. VISA-02 does not imply a collection assignment. Artwork never changes server-owned earned state.

ART-01 coverage audit is complete: these approved packages cover the previously identified flat compass, ship hero, plane/path, generic visa and Likes/Badges icon gaps. No further avatar or Home/Passport icon design is needed. Prepare optimized derivatives at integration/ingestion; do not bundle full-size masters.

## Discover, Updates and Login — approved December 29

Muse reports approved Day/Night concepts (Drive Source sheets) and complete transparent artwork packages, manifests with SHA-256, contact sheets, and implementation handoffs. Verify files and provenance during integration; concept copy and sample metrics are illustrative.

| Page | Approved package | Implementation handoff |
|---|---|---|
| Discover | [DC-01 brewery, DC-02 globe pin, DC-03 search, DC-04 bell](https://drive.google.com/drive/folders/1Y96UMXGW2g_BBl7u0EACOa4cCZgWDsEW) | [Discover handoff](https://drive.google.com/file/d/1xTTB7Sk78aVEsGJzQnJQvjerJHWCuDFU/view) |
| Updates | [UP-01 friends](https://drive.google.com/drive/folders/1Z1hybNkq-GMaMi2vWYLaYv0UoDOr_2tx) | [Updates handoff](https://drive.google.com/file/d/1mDo5occwebnqXQ1MJ1PwLGtLJ87NceZL/view) |
| Login | [LG-01 mail, LG-02 lock, LG-03 eye](https://drive.google.com/drive/folders/1j3RK3vgdHs5lri0dLIg1_ibkgiUFKHL4) | [Login handoff](https://drive.google.com/file/d/18FkZQLhEgrVjjiemKg52sBEEPtTArvOv/view) |

- Discover: compass/header and bell, search, style chips, brewery shelves, collection catalog and clear beer results. Collection progress may appear only when backed by confirmed personal data; never imply zero after a failed read. No fabricated distances, ratings, ABV or location tracking.
- Updates: paper-plane heading, Friends access, follow request accept/decline, recent notifications with server-backed unread dots. Map supported types and actions; retain safe unknown-type handling and existing read semantics.
- Login: ship/compass identity, email/password, visibility control, recovery, Google/Apple and registration. Official provider marks only, preserve availability and cancellation states, no authenticated tab bar.

Reuse the approved artwork and semantic theme. Additional visual concepts should first reuse existing assets and identify actual gaps before generating new masters.

## Remaining screen designs — approved December 29

Frank reports that all six groups have approved Day/Night concepts in Drive Source sheets and packages in Design Assets. Muse supplies the individual implementation handoffs, transparent masters where new art is required, SHA-256 manifests and contact sheets. The handoffs were located and read; master bytes/hashes and provenance must be validated on implementation. New artwork is limited to the recorded package IDs.

| Group | New assets | Drive package | Implementation handoff |
|---|---|---|---|
| Beer Detail | BD-01–05 | [Package](https://drive.google.com/drive/folders/13CLKtVTMReLDEX6-cYtZR2kxRzMVWs1E) | [Handoff](https://drive.google.com/file/d/1TFrZNrpSqCfaq36Eb-_sWrTzI3yU9haq/view) |
| Collections | Reuse; no new masters | [Package](https://drive.google.com/drive/folders/1uCN09_WC9Hgm49c8jsqRu8_G4Wh_iej9) | [Handoff](https://drive.google.com/file/d/10hgT-pkyT04_Wb4QbCMd1tAJOnWISZ7c/view) |
| Social Profiles | SO-01 | [Package](https://drive.google.com/drive/folders/1gHPp34TS7nqgBsbudPfQl1f2Oza6PiTe) | [Handoff](https://drive.google.com/file/d/178leL7uE_MW2WUDqjmja5o8-Dl979mE6/view) |
| Account | AC-01–05 | [Package](https://drive.google.com/drive/folders/1gD4U5N2p9WEOQ6NmwrzIl51orIa70Eq3) | [Handoff](https://drive.google.com/file/d/1gh__T-JNZPM1KYwVU6P_x_66N8jRlSo2/view) |
| Brewery Category | Reuse; no new masters | [Package](https://drive.google.com/drive/folders/1wa8zc9cP3UBbWUUpVwrwvjesB2y4wlVr) | [Handoff](https://drive.google.com/file/d/19wSmJT7ghny2DRkmk674p2O8mbfOZIn3/view) |
| Shared States | SS-01–03 | [Package](https://drive.google.com/drive/folders/1e7Kn4EqZSF8lI6NDIGRK4kg6gOgAQmRo) | [Handoff](https://drive.google.com/file/d/1zir_xvc7R3ySMO49FEueE3tiU4IgFSVN/view) |

### Corresponding beer artwork (all beer surfaces)

Resolve the actual beer's approved product image first, then an owned category/style illustration, then the bundled AV-10 glass fallback. Use fixed-aspect contain-fit art slots, a semantic surface background, stable layout and readable labels outside artwork. Reuse the shared resolver/rendering behavior across Discover, Home/recent beers, Passport, Beer Detail, collections, profiles, brewery/category and other beer rows. Maintain D6/D7's approved contract, provenance and independent glass/background resolution; the local fallback does not authorize schema or production changes. Artwork never changes tried/liked, progress, privacy or earned stamps.

Other design constraints: collection progress and completion must be confirmed by server data; unknown/failed reads must not imply completion or zero. Filter known empty collections only while preserving existing catalog and detail contracts. Profiles use Passport stamps terminology. The Beer Detail concept shows no tab bar; the approved four-tab navigation behavior remains authoritative, and any change to detail tab visibility requires Frank's review. New share/help/appearance/notification controls and recommendation examples are supported only when existing functionality and real data back them. Preserve existing provider availability, privacy rules, and account deletion protections. Integrate curated avatar picker behavior with D7 once supported; until then use existing avatar/initials behavior. Do not add custom uploads. Shared states keep prior data, show honest retry copy, support accessibility and reduced motion.

## Avatars and artwork package

The approved catalog has IDs AV-01 through AV-13: captain, sailor, fisherman, explorer, lighthouse, compass rose, tall ship, hop, beer barrel, beer glass, mountain, anchor, airplane. The approved Drive folder is [Avatars - Approved Duotone](https://drive.google.com/drive/folders/1wzqdXY8XaP-1bagu2RghfzxwTuFKMDhK). Frank reports that it contains 26 masters, `avatar-catalog-manifest.json`, and a contact sheet; the 26 local 256×256 previews are not in Drive. Frank's file-by-file local inspection found transparent 1024×1024 RGBA Day/Night masters whose SHA-256 hashes match the manifest. The following are the first 12 characters of each Day/Night SHA-256 pair, as supplied by Frank:

| ID | Day | Night |
|---|---|---|
| AV-01 | `deb454fa280e` | `c8f549dd16b1` |
| AV-02 | `5406ae98f2cc` | `dbb8d254adf3` |
| AV-03 | `23a9004bf920` | `7789018e22f4` |
| AV-04 | `f93ce30a5c65` | `632381bbc282` |
| AV-05 | `a0486e2abfbe` | `a85f7e7064f6` |
| AV-06 | `de5da886f439` | `6547f8a99aff` |
| AV-07 | `f50384b0191d` | `3289064d05c0` |
| AV-08 | `20b1bd8bf5d5` | `4180b7ed9e98` |
| AV-09 | `7c76601c3f3c` | `47f2c7ca3ae4` |
| AV-10 | `2057d2ec9115` | `feef25a97f39` |
| AV-11 | `c008e4bd804e` | `697291fb5c3e` |
| AV-12 | `4da3dde0b49f` | `7c401448accb` |
| AV-13 | `c2751751f63b` | `70cf59551039` |

Visual review passes the approved direction. However, subjects fitted to a 720 px box do not all pass the strict 80% circle (radius 409.6 px). Exceeding variants and measured extents: AV-01 Day 470.7 px; AV-02 Night 416.3 px; AV-03 432.2 px; AV-04 Night 422.7 px; AV-05 455.7 px; AV-07 474.9 px; AV-11 434.4 px; AV-13 Night 482.0 px. AV-06, AV-08, AV-09, AV-10 and AV-12 pass. Do not call the eight variants compliant. Frank approved preserving the approved masters and fitting reproducible derivatives to the 80% circle during ingestion; master files and hashes remain unchanged. This does not authorize ingestion. AV-02 Night hair is gold while Day hair is navy; AV-13 Night plane angle differs from Day; Frank accepts both differences as-is. Frank confirms the artwork was created by Frank and Muse from Frank's prompts, with no third-party artwork, text, or marks, and approves its use in BeerPassport. This is owner-confirmed provenance/rights, not independent verification. The 26 256×256 previews exist locally and are absent from Drive; Frank approved keeping them local and not uploading them. Generate previews from fitted derivatives during ingestion so they match shipped crops.

Custom uploads and external avatar URLs are out of scope. Artwork alone never alters user data, progress, or badge-earned state. Bundle optimized/downscaled derivatives, never full masters.

## Typography and approval

Fraunces display typography uses `fontFamilies.display`; verify that the actual font is bundled for the release build. Body and controls continue using the approved platform sans styles. Frank approves new or materially changed visual art and composition before broad rollout. For Muse-generated artwork, the provenance/rights basis is owner-confirmed by Frank as described above; preserve that attribution in manifests and records. Publication and production activation have separate authorization gates.

