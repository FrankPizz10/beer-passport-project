# Heritage flat duotone design standard

**Status:** CTO-approved 2026-12-23. This is the durable visual preference record for new Heritage design and artwork work. Follow [DEC-009](../../decisions/009-heritage-flat-duotone-artwork-and-avatars.md), [DEC-006/007](../../LAUNCH_DECISIONS.md), and the [Heritage 2.0 implementation plan](Heritage_2.0_Implementation_Plan.md).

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
- Earned visas are rectangular perforated stamps, each with one bold flat duotone icon and collection name. Show one dashed next-visa slot and a dotted flight-path accent with a small plane.
- Generic visa art is the fallback for every badge until per-collection art is assigned. Show an item as earned only when server-confirmed.
- Preserve the approved Passport layout reference while restyling its artwork flat duotone. No Favorites feature.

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

Visual review passes the approved direction. However, subjects fitted to a 720 px box do not all pass the strict 80% circle (radius 409.6 px). Exceeding variants and measured extents: AV-01 Day 470.7 px; AV-02 Night 416.3 px; AV-03 432.2 px; AV-04 Night 422.7 px; AV-05 455.7 px; AV-07 474.9 px; AV-11 434.4 px; AV-13 Night 482.0 px. AV-06, AV-08, AV-09, AV-10 and AV-12 pass. Do not call the eight variants compliant. Frank approved preserving the approved masters and fitting reproducible derivatives to the 80% circle during ingestion; master files and hashes remain unchanged. This does not authorize ingestion. AV-02 Night hair is gold while Day hair is navy; AV-13 Night plane angle differs from Day; no change requested. Frank confirms the artwork was created by Frank and Muse from Frank's prompts, with no third-party artwork, text, or marks, and approves its use in BeerPassport. This is owner-confirmed provenance/rights, not independent verification. The 26 256×256 previews exist locally and are absent from Drive; Frank approved keeping them local and not uploading them. Generate previews from fitted derivatives during ingestion so they match shipped crops.

Custom uploads and external avatar URLs are out of scope. Artwork alone never alters user data, progress, or badge-earned state. Bundle optimized/downscaled derivatives, never full masters.

## Typography and approval

Fraunces display typography uses `fontFamilies.display`; verify that the actual font is bundled for the release build. Body and controls continue using the approved platform sans styles. Frank approves new or materially changed visual art and composition before broad rollout. Rights/provenance acceptance is a separate prerequisite to declaring an asset complete. Publication and production activation have separate authorization gates.

