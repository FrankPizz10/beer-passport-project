# Digital Artwork Mapping Contract and Component Specifications (Batch 2)

> **Decision reconciliation (2026-12-23):** This mapping contract remains the technical reference where compatible. Its final section's pending/proposed TD-7 wording is historical and superseded by approved TD-7 in [TECHNICAL_DECISIONS.md](../../TECHNICAL_DECISIONS.md). DEC-009's flat duotone style and generic visa fallback apply to artwork/rendering. Follow the [Heritage 2.0 implementation plan](Heritage_2.0_Implementation_Plan.md) and [flat duotone design standard](Heritage_Flat_Duotone_Design_Standard.md) for active style, catalog and stage gates; exact composition values still require visual calibration.

**Status:** proposed contract for Frank's review. Design and contract work
only: no migrations, APIs, imports, or publication are authorized by this
document. Batch 3 implements the data foundation only after this contract
is reviewed.

**Sources reviewed (2026-12-11):**

- `Digital_Artwork_and_Admin_Preview_Plan.md` and
  `Digital_Artwork_Implementation_Batches.md` in this hub (main `12c3c42`).
- `Heritage_Prototype_Audit_and_Spec.md` (audit date 2026-12-10) and the
  Heritage primary flow concept PNG in Drive. Figma working frames were
  not edited; frame references below are the audit's stable links. The
  grayscale flow and Day/Night proposal pages are still changing, so
  every dimension tied to them is marked provisional.
- Server `release/2.0` head `183c6ee`: `prisma/schema.prisma`,
  `src/Discovery/images.ts` (current TD-7 resolver),
  `src/Discovery/serialize.ts` (current image fields).
- Admin `master` head `36f19f4` (Batch 1 scanner merged, PR #70):
  `scripts/artwork-inventory/`, discovery review routes
  (`discoveryDecisions.ts`, `discoveryImages.ts`, `imageApprovals.ts`,
  `collectionAdmin.ts`), and the review queue components.
- The digital art vault (Drive `1-0qa_qGt72xY0CJYYKQhFpH_uNdSdaKA`) as a
  design source: scene Day/Night pairs, glassware and can range, 12
  stamps in Day and Night, passport covers, icon and splash options.
  Vault contents were inventoried in Batch 1 planning; nothing is
  imported by this batch.

**Not verified:** the current S3/CloudFront deployment, its permissions,
and its cost. The companion plan records an approved S3 + CloudFront
direction and a $0-15/month target; this contract does not claim either
is live. Batch 4 must verify actual configuration before choosing
delivery. Rights status of vault assets beyond owner-supplied access is
likewise unverified (the audit says the same).

## 1. Roles, targets, and resolution

### 1.1 Asset roles

A role is what a piece of artwork is for, independent of where it is
assigned. One artwork identity has exactly one role.

| Role | Meaning | Vault examples |
|---|---|---|
| `scene` | Background line art for a surface band or card | Americana scene Day/Night pairs, lighthouse banner |
| `glassware` | Foreground vessel or can illustration | Standard pint, tulip, stein, can range |
| `collection_stamp` | The unique Passport stamp identity for one collection | 12 stamp motifs, Day and Night |
| `passport` | Passport cover and identity art | Covers A-D |
| `icon` | App icon artwork | Icon options A-M, legacy |
| `screen_art` | Full-screen or empty-state art | Splash, recovery lighthouse |

Source sheets are not assignable. A sheet must be separated into
individuals and reviewed before any individual gets a role (Batch 1
manifest `kind` field records this).

### 1.2 Valid assignment targets

Assignments attach a published artwork version to a target for one role.
Only these combinations are valid; the database enforces them (section 2).

| Target | `scene` | `glassware` | `collection_stamp` | `passport` | `icon` / `screen_art` |
|---|---|---|---|---|---|
| Beer | override | override | no | no | no |
| Style | default | default | no | no | no |
| Category | default | default | no | no | no |
| Brewery | brewery surfaces only (see 1.4) | no | no | no | no |
| Collection | designated scene | no | designated stamp (unique) | no | no |
| Global component | default | default | generic stamp only (2.4) | designated cover | designated |

Global components are named slots, not rows a reviewer invents:
`home.hero`, `screen.empty_state`, `screen.recovery`, `app.icon`,
`app.splash`, `passport.cover`, plus the per-role global defaults
`global.scene.default`, `global.glassware.default`, and
`global.stamp.generic` (the shared generic fallback stamp, 2.4). The
generic stamp slot is the only global target valid for the
`collection_stamp` role, and it is not a collection designation.

Assignments key on stable database IDs (beer, style, category, brewery,
collection), never on names or filenames. Nothing is inferred from a
beer's name, a brewery's geography, or a style's label; a mapping exists
only because a reviewer created it.

### 1.3 Resolution: foreground and background separately

Scene (background) and glassware (foreground) resolve independently. A
beer can inherit its scene from its category and its glassware from its
style at the same time. For each role, first published match wins:

1. Beer override assignment.
2. Style default assignment.
3. Category default assignment.
4. Global role default assignment.
5. Bundled client fallback (section 1.5).

Only **published** assignments participate. Draft assignments are visible
in admin preview and nowhere else. Resolution returns, per role: the
artwork identity, version, variant actually selected, derivative URL set,
placement metadata (section 3), and the **source** of the decision
(`beer_override`, `style_default`, `category_default`, `global_default`,
`bundled_fallback`) so admin and diagnostics can explain inheritance
without re-deriving it.

Collection scene and stamp do not use this chain. A collection's scene
is its designated assignment or the global scene default. Its stamp
follows the single missing-stamp rule in 2.4: the designated unique
stamp when one is published, otherwise the generic fallback stamp,
always labeled as generic and never presented as the collection's own.
Collections never inherit art from member beers.

### 1.4 Brewery precedence: unresolved decision, with recommendation

Brewery artwork is valid for brewery surfaces (brewery page header,
brewery rows). Whether a brewery scene should also appear as the
background on that brewery's beer detail pages is **Frank's open
decision** from the companion plan.

**Recommendation: no, not in the beer resolution chain.** Beer detail
scene precedence stays beer, style, category, global. Reasons: style and
category scenes communicate what the beer is, which is the discovery
signal; brewery scenes would make every beer from one brewery look
identical and silently override curated style mappings whenever a brewery
gets art. If Frank wants brewery identity on beer detail later, add it
as an explicit step between beer override and style default in a
contract revision, with admin preview showing the change in inheritance
before publication. The schema in section 2 supports either choice
without migration, because brewery scene assignments exist either way;
only the resolver order changes.

### 1.5 Theme variants and missing-variant behavior

Each artwork version may carry variants: `day`, `night`, `transparent`
(for foreground cutouts), or `other`. Variants are part of the same
identity and version; a Day scene and its Night pair are one assignment,
not two.

Resolution is theme-aware and deliberate:

- The client requests a theme (`day` or `night`). If the resolved
  assignment's version has that variant, it is used.
- If the Night variant is missing, resolution does **not** silently fall
  through to a lower-precedence assignment that happens to have Night
  art. The assignment decision stands; the Day variant is served with
  `variant_fallback: "day_for_night"` in the response. **Visual proposal,
  pending Frank and design review:** the client presents it on a
  Day-toned matte card (the cream-card treatment) so navy line art never
  sits directly on the Night canvas. The reverse (Night art in Day
  theme) mirrors the same proposal. Until the treatment is approved,
  the contract guarantees only the data behavior (same assignment,
  sibling variant, labeled fallback); the presentation is not settled.
- A `transparent` glassware variant is theme-neutral and satisfies both
  themes without fallback marking.
- Admin surfaces missing variants as a coverage warning on the
  assignment, so gaps are a curation queue, not a surprise.

Rationale: falling through would make a beer's artwork change identity
between themes, which breaks recognition and makes admin preview lie
about what ships. The proposed matte presentation would keep identity
stable and the gap visible, pending the visual review above.

### 1.6 Bundled fallback

The mobile client bundles a minimal fallback set so surfaces never render
blank offline or on art failure: one scene (lighthouse coast), one
glassware (standard pint outline), one stamp (hop). Bundled fallback is
the last step of resolution and also the client-side behavior when a
derivative fails to load. It is versioned with the app, not the catalog.

## 2. Data model proposal

### 2.1 Relationship to existing Prisma models

Existing models stay authoritative for what they own: `beers`, `styles`,
`categories`, `breweries`, `collections`, `collection_beers`,
`user_badges` (earned state and progress), `beverage_images` and
`image_review_events` (historical third-party photo records and their
decisions). Artwork adds new tables; it does not repurpose
`beverage_images`, whose per-beer photo workflow, provenance fields, and
review history keep their meaning.

**User progress and earned badges are independent of artwork.**
`user_badges.earned`, `progress`, and `earned_at` are written only by
the existing badge logic. Assigning, publishing, retiring, or rolling
back artwork never awards, revokes, or recalculates a badge. The stamp
artwork a user sees for an earned badge is resolved at read time from
the collection's current published stamp assignment.

### 2.2 Proposed tables (Batch 3 implements; names provisional)

- **`artwork_assets`**: reusable identity. `id`, `role`, `title`,
  `status` (`draft`, `approved`, `retired`), `provenance` (source kind,
  vault path or Drive ID when supplied, rights status), `created_by`,
  timestamps. Identity is independent of any beer or collection.
- **`artwork_versions`**: immutable version of an asset. `id`,
  `asset_id`, `version_number`, `status` (`draft`, `approved`,
  `published`, `superseded`, `retired`), master storage key, master
  SHA-256 (the Batch 1 manifest identity), dimensions, alpha presence,
  `created_by`, `reviewed_by`, timestamps. A new master file is a new
  version; published versions never mutate.
- **`artwork_variants`**: theme variant of a version. `id`,
  `version_id`, `variant` (`day`, `night`, `transparent`, `other`),
  master key and hash for that variant's file. Unique
  `(version_id, variant)`.
- **`artwork_derivatives`**: prepared renditions of a variant for a
  slot class (section 3). `id`, `variant_id`, `slot_class`, width,
  height, format, byte size, SHA-256, storage key. Derivatives are
  regenerable from the master; the hash pins what was published.
- **`artwork_assignments`**: role-specific assignment. `id`, `role`,
  target columns with real foreign keys (`beer_id`, `style_id`,
  `category_id`, `brewery_id`, `collection_id`, `global_slot`), exactly
  one target set (check constraint), `asset_id`, `version_id`,
  `status` (`draft`, `published`, `retired`), placement overrides
  (focal point, anchor, scale; section 3.3), `created_by`,
  `published_by`, timestamps.
- **`artwork_assignment_events`**: append-only history. `id`,
  `assignment_id`, `event` (`created`, `published`, `retired`,
  `rolled_back`, `placement_changed`), actor, previous and new version
  references, note, timestamp. Mirrors the existing audit pattern in
  discovery decisions: state change and audit row in one transaction,
  status predicate as the concurrency guard.

Typed foreign keys are deliberate. Polymorphic target references without
enforceable ownership are rejected, per the batch guardrails.

### 2.3 Ownership, role compatibility, and publication concurrency

These are database-enforced, not service conventions:

- **Version ownership:** `artwork_versions` carries a unique key
  `(id, asset_id)`. `artwork_assignments` references it with a composite
  foreign key `(version_id, asset_id)`, so an assignment can never point
  at a version belonging to a different asset. Variants and derivatives
  chain the same way (`(id, version_id)` unique keys), so a derivative
  cannot be attached to the wrong variant or version.
- **Role compatibility:** `artwork_assets` carries a unique key
  `(id, role)`. Assignments reference it with a composite foreign key
  `(asset_id, role)`, so an assignment's role always equals its asset's
  role. Target-role validity from 1.2 is a check constraint enumerating
  the allowed (target column, role) combinations, with exactly one
  target column non-null. An invalid combination cannot be inserted by
  any path, including manual SQL by a privileged role.
- **One published assignment per (target, role):** partial unique
  indexes per target type, e.g.
  `UNIQUE (beer_id, role) WHERE status = 'published' AND beer_id IS NOT NULL`,
  and the stamp index in 2.4. Drafts are unconstrained.
- **Publication transaction:** lock the assignment row, verify asset and
  version are assignable (2.5), retire the currently published
  assignment for that (target, role), publish the draft, increment the
  artwork revision (5.3), and write all audit events, in one
  transaction. State change and audit rows commit or abort together;
  there is no partial audit.
- **Two simultaneous first publications** (no currently published
  assignment to retire): both transactions proceed until the partial
  unique index arbitrates. Exactly one commits; the other's insert or
  update violates the index, its transaction aborts in full (no state
  change, no audit rows, no revision increment), and the reviewer gets
  a conflict response naming the assignment that won. The same
  arbitration covers simultaneous stamp publications for two
  collections and publish-versus-retire races. Application code must
  translate the unique violation into that conflict response, never
  retry silently into a second publication.
- **Concurrency guard:** status-predicate updates, matching the existing
  admin decision pattern; a concurrent transition matches zero rows and
  aborts with a conflict.
- **Publish versus retirement locking:** every transaction that
  publishes, retires, or rolls back takes row locks in one global
  order: asset rows, then version rows, then assignment rows, then the
  artwork revision counter. Within each class, rows are locked in
  ascending primary-key order, so two transactions touching overlapping
  sets of assets, versions, or assignments always contend for the same
  first row instead of crossing. The revision counter is a single row
  and always last. Publication locks the asset and version
  rows and re-checks assignability (2.5) under those locks; asset or
  version retirement takes the same locks before changing status.
  Exactly two outcomes are possible: retirement commits first and the
  publication then sees the retired state and is refused with a clear
  error, or publication commits first and retirement proceeds afterward
  with the new pin resolving under the retired-version rule (2.5).
  There is no interleaving where a publication slips past a retirement
  check. The fixed lock order prevents deadlocks between concurrent
  publish, retire, and rollback transactions that follow it. A
  database-detected deadlock can still occur against work outside this
  protocol; the victim transaction aborts in full (no state change, no
  audit rows, no revision increment) and the reviewer receives the same
  conflict response as a uniqueness race, with guidance to re-check the
  current published state and re-confirm. Publication is never retried
  automatically after a deadlock, because the state it was confirmed
  against may have changed. Batch 3 acceptance includes a forced
  deadlock test proving the abort, the conflict response, and the
  absence of partial audit.

### 2.4 Collection stamp uniqueness

**Decision proposed for Frank's confirmation:** stamp uniqueness applies
to **published assignments**: one `collection_stamp` asset may be the
published designated stamp of at most one collection at a time. Draft
assignments may tentatively reference the same stamp (reviewers can
compare), but publishing a second collection with an already-published
stamp is refused with a conflict naming the owning collection.

Enforcement: partial unique index on `artwork_assignments (asset_id)
WHERE role = 'collection_stamp' AND status = 'published'`. The index
deliberately spans both collection targets and the
`global.stamp.generic` slot, which reconciles the two rules: a stamp
asset may be published in exactly one place, either as one collection's
designated stamp or as the shared generic stamp, never both and never
for two collections. Publishing the generic stamp therefore cannot
collide with a designation, and designating the current generic stamp
for a collection is refused until the generic slot is moved to another
asset. Variants and versions of the same stamp identity do not create
loopholes, because uniqueness is on the asset, not the version. Until a
generic assignment is published, the bundled hop stamp fills the slot
client-side under the same `generic_fallback` labeling.

Exceptions and legacy handling:

- **Missing-stamp rule (the only one):** when a collection has no
  published designated stamp assignment, resolution returns the global
  generic stamp (bundled hop until a global stamp default is published)
  with `stamp_source: "generic_fallback"` and `is_designated: false`.
  The generic stamp is shared by every such collection; it is not
  unique, not the collection's stamp, and must never be presented as
  one. Presentation: always the neutral treatment from 3.6 with a label
  that distinguishes it (for example "Stamp coming soon"), even for
  users who have earned the badge; earned status is conveyed by text
  and progress, never by giving the generic stamp the earned treatment.
  When a designated stamp is later published, read-time resolution
  shows it immediately, in earned treatment for users who already
  earned the badge. A collection without a designated stamp is
  publishable only under the gate Frank approves (section 6.3); the
  recommended gate requires a designated scene and an exclusive stamp,
  or an explicitly recorded exception with actor and reason in the
  assignment event history.
- Existing collections predate artwork. They start with no assignments,
  resolve scene to global default and stamp to bundled fallback, and are
  curated in Batch 8. No backfill invents mappings.
- Retiring a collection (`collections.retired_at`) does not delete its
  assignments or stamp claim history; its published stamp assignment is
  retired in the same operation, freeing the stamp identity for reuse
  only after that retirement is recorded.

### 2.5 Asset, version, and assignment lifecycles

- **Asset:** `draft` (created, under review), `approved` (assignable),
  `retired` (no new assignments or publications). Asset approval is
  about the artwork identity and rights basis.
- **Version:** `draft`, `approved`, `superseded` (a newer version of
  the same asset is approved; informational, set when the newer version
  is approved), `retired`. There is no version-level "published" state;
  publication is an assignment property, which removes the ambiguity
  between publishing a version and publishing an assignment.
- **Assignment:** `draft`, `published`, `retired`.
- **What can be assigned:** a draft assignment may reference a draft or
  approved version of a draft or approved asset, so reviewers can
  preview unapproved art in context. Publication requires asset
  `approved` and version `approved` (or `superseded`, which was approved
  and remains valid for existing pins; new publications should use the
  newest approved version and admin warns otherwise). Retired assets
  and versions can never be newly assigned or published.
- **Publishing a new version** changes nothing for existing assignments:
  they pin their version and keep resolving it. Upgrading an assignment
  is an explicit publish action per assignment, with before/after
  preview and an impact list of assignments still pinning older
  versions.
- **Retiring a version used by multiple assignments:** existing
  published assignments keep resolving that version, so no live surface
  blanks; new assignments and publications referencing it are refused.
  Admin shows every affected assignment before confirming retirement,
  and replacement is a deliberate per-assignment publish, never a
  silent cascade. Retiring an asset behaves the same way across all its
  versions.

### 2.6 Retirement and rollback

- **Retire an assignment:** status to `retired`, event written,
  resolution falls through to the next precedence step immediately.
  Nothing is deleted.
- **Rollback:** republishing the previous assignment (or previous
  version of the same assignment) in one transaction, recorded as
  `rolled_back` with the superseded reference. Because versions and
  derivatives are immutable and hash-pinned, rollback restores exact
  bytes, not a re-render. Rollback is a publication and obeys the same
  assignability gates: if the version being rolled back to has since
  been retired, the rollback is refused, naming the retired version.
  The explicit recovery paths are un-retiring that version (a
  `retired` to `approved` transition, audited, refused while its asset
  is retired) and then rolling back, or publishing a replacement
  assignment instead. Rollback never silently resurrects retired art,
  and a refused rollback changes nothing.
- **Retire an asset or version:** blocks new assignments and new
  publications; existing published assignments keep resolving until
  replaced, so retirement never blanks a live surface. Admin shows
  affected assignment count before confirming.
- **Version supersession:** publishing a new version of an asset does
  not move existing assignments. Assignments pin a version; upgrading an
  assignment to a newer version is an explicit publish action with
  before/after preview (section 4).

### 2.7 Existing photo records

`beverage_images` rows and `image_review_events` are preserved as
historical records with their provenance and decisions intact. They are
not migrated into artwork tables and not deleted by this program. The
current resolver (`src/Discovery/images.ts`) keeps serving them until
the API contract in section 5 supersedes it under Frank's TD-7 decision
(section 7). Any later retention or removal of photo records is a
separate explicit decision.

## 3. Component slots

Values link to the audit's frames and the concept PNG. The grayscale
flow (page `01 · Grayscale clickable flow`, 390 x 844 frames) fixes
structure and navigation; the concept PNG and Day/Night proposal page
fix visual treatment. Neither is final: **every numeric value below is
provisional** until the colored pilot frames are reviewed, and each slot
records the frame it derives from so changes trace back. Frame IDs are
references, not the contract; the contract is this section.

Shared rules for all slots:

- Page gutters 16-24 pt, 8 pt spacing rhythm, touch targets at least
  44 x 44 pt (audit pilot specs, provisional).
- Scene art is line art with deliberate empty space; it is never
  stretched. Fit is `cover` with a recorded focal point, or `contain`
  where the full composition matters (stamps, covers).
- Text never sits on busy line work. Overlays sit on the scene's empty
  region or on a surface-colored scrim; contrast follows the theme
  tokens in the audit (Day canvas `#FAF7F1`, Night canvas `#081723`,
  earned golds `#D5B06B` / `#EECC70` for confirmed stamp fill only,
  never gold text on cream).
- Derivatives are prepared per slot class at 1x/2x/3x of the slot's
  point size, PNG for alpha-bearing art, and the response carries
  width, height, and hash so clients can reserve space and cache safely.

### 3.1 Beer card (`discover_card.scene`, `discover_card.foreground`)

Reference: concept Discover screen (numbered Top picks with glass
thumbnails); grayscale `02 Discover` (node `2:12`).

- Layout: horizontal row card, full content width, provisional height
  96 pt. Scene occupies the card background at low visual weight or a
  right-side band; foreground glass thumbnail left, provisional
  56 x 72 pt.
- Scene fit: `cover`, focal point right-of-center so line work clears
  the text block. Safe area: left 60% of the card is text territory
  (beer name, brewery, style/ABV); scene detail must stay out of it or
  sit under a surface scrim at provisional 85% opacity.
- Foreground: `contain`, bottom-anchored, never cropped; transparent
  variant preferred, cream matte chip when only opaque art exists.
- Responsive: card width follows content width (320-430 pt); height
  fixed; long beer names wrap to two lines before truncating, brewery
  and style truncate first. Narrow width (320 pt) drops the scene band
  to background-only so text keeps its measure.
- Variants: Day and Night scene; glassware transparent or Day on matte.

### 3.2 Beer detail (`beer_detail.scene`, `beer_detail.foreground`)

Reference: concept Beer detail (large glass, coastal scene, serif name,
fact rows, navy Mark tried); grayscale `03 Beer Detail · Not tried`
(node `2:17`); audit asset register (lighthouse banner anchored right,
standard pint layered in the blank left area).

- Hero band: full content width, provisional aspect 390:300. Scene
  `cover`, anchored right (lighthouse composition); focal point recorded
  per assignment so other scenes anchor to their subject.
- Foreground glass: provisional height 55% of hero height, anchored
  bottom-left with 24 pt inset, `contain`, never cropped. Scale is a
  placement field (3.3), default 1.0, reviewer-adjustable 0.7-1.3.
- Clearance: back button and any header actions sit above the hero on
  canvas, not on art. Beer name, brewery, style/ABV rows, and actions
  (Mark tried, Like, Share) sit below the hero on canvas; no text or
  button overlays the scene except an optional earned-stamp mark in the
  hero's top-right safe corner when the beer is tried.
- Transparency: foreground cutout preferred. The standard pint master is
  opaque with cream backing (audit: transparency not verified); until
  Frank chooses cutout versus matched matte, the slot accepts either and
  admin preview shows both treatments. This choice is open (section 7).
- Responsive: hero aspect holds across widths; on narrow widths the
  glass scale steps down before the scene crop tightens, so the subject
  is never clipped. Text scaling affects below-hero content only.

### 3.3 Placement metadata (per assignment, with slot defaults)

`focal_point {x, y}` (0-1, scene crop anchor), `foreground_anchor`
(`bottom_left`, `bottom_center`, `center`), `foreground_scale`
(0.7-1.3), `scrim` (`none`, `surface`), `matte` (`none`, `day_card`,
`night_card`). Defaults live in the slot contract; assignments store
only overrides. The API returns effective placement with each resolved
role so mobile and admin preview render identically.

### 3.4 Collection card (`collection_card.scene`)

Reference: concept Home Continue collection card; grayscale
`18 All Collections`; audit collections catalog/detail distinction.

- Layout: full-width card, provisional aspect 358:140. Scene `cover`
  across the card, focal point recorded; stamp thumbnail (the
  collection's designated stamp, unearned treatment) at right,
  provisional 64 x 64 pt, `contain`, perforated frame preserved.
- Text: collection name and difficulty/description on the left safe
  area under a surface scrim; personal progress (only when server data
  exists, never invented) as text plus a thin progress bar below the
  name, clear of scene subject.
- Catalog versus personal: same slot, different data. Catalog cards
  show no progress; personal cards show server progress. Artwork
  resolution is identical.
- Responsive: aspect holds; stamp thumbnail shrinks last. Long names
  wrap two lines; description truncates.

### 3.5 Collection detail (`collection_detail.scene`)

Reference: grayscale `16 Collection Detail · In progress`; concept
Passport saved progress card.

- Header band: full width, provisional aspect 390:220, scene `cover`
  with focal anchor; designated stamp large at right or overlapping the
  band's bottom edge, provisional 96 x 96 pt.
- Below: name, description, server progress and earned state, member
  beer list (beer cards, 3.1). Earned state shows the stamp in earned
  treatment (3.6) only from server-confirmed `user_badges`.
- Clearance: back action above the band; no text on scene except the
  stamp mark.

### 3.6 Passport stamp (`passport.stamp`, `collection.stamp`)

Reference: concept Recent stamps and Passport saved (perforated stamp,
gold hop, radiating lines); grayscale `15 Your Badges`,
`17 Collection · complete + badge earned`; vault 12-stamp Day/Night set.

- Slot: square, provisional 72 x 72 pt in grid, 120 x 120 pt in detail
  and earned-confirmation surfaces. Fit `contain`; perforated border is
  part of the artwork and is never cropped.
- Earned treatment: full-color stamp on surface, earned gold used as
  fill/accent per theme tokens, plus a text label ("Earned" with date
  when `earned_at` exists). Unearned/locked treatment: same artwork at
  reduced opacity with a grayscale or outline treatment and a
  "Not yet earned" label. State is never conveyed by color alone.
- The treatment is a client rendering of server state over shared
  artwork. Earned state is never baked into the asset, and sample
  progress in admin preview grants nothing.
- Generic fallback stamps (`is_designated: false`, section 2.4) always
  render in the neutral treatment with a distinguishing label, including
  for earned users. Only a collection's designated stamp may render in
  earned treatment.
- Adjacent-stamp legibility: grid previews must show stamps side by
  side at slot size; motifs that read identically at 72 pt fail review
  even if distinct at full size.
- Variants: Day and Night stamp art; missing Night follows 1.5; the matte-card presentation there is a
  visual proposal pending review, and stamps are its safest case
  because the perforated frame defines its own field.

### 3.7 Global slots

`home.hero` (concept Home navy hero, lighthouse art, gold Discover
pill; grayscale `01 Home` node `94:411`): full-width band, provisional
aspect 390:260, scene `cover` anchored right, headline and CTA in the
left safe area on banner field. `passport.cover`: contain, cover aspect
preserved, decorative only. `app.icon` and `app.splash`: identity slots,
filled from the icon/splash options once Frank decides; Expo size sets
already exist in the vault. `screen.empty_state` and `screen.recovery`
(concept Recovery): centered art, provisional max width 240 pt, text and
retry action below on canvas.

## 4. Admin previews

Previews render in admin on site, responsively, with no simulator. They
consume the same resolution and placement contract as mobile: one
server-side resolver produces resolved roles, sources, variants, and
effective placement; admin preview and the mobile API both render that
output. Where renderers cannot share code (React Native versus web),
shared contract fixtures (section 5 examples) plus screenshot comparison
of representative cases are the parity check, and the preview is labeled
an approximation.

Preview surfaces: Discover beer card; beer detail (scene, glass, name,
brewery, style/ABV, action placement); collection card (catalog and
personal); collection detail; Passport stamp grid with adjacent stamps;
optional Home hero and recovery.

Every preview shows:

- **Draft versus published:** side-by-side or toggle, with the draft
  clearly labeled; publishing is a separate confirmed action. Previews
  never mutate published assignments, content, progress, or badges.
- **Inheritance explanation:** per role, the resolved source
  (`beer_override`, `style_default`, and so on) with a link to the
  assignment that supplied it, and the affected-object count when
  editing a shared default ("this style default affects 1,240 beers"),
  with examples.
- **Widths:** narrow (320 pt) and standard (390 pt) renderings.
- **Long text:** sample long beer and collection names and descriptions,
  plus the real candidate's text when reviewing content.
- **States:** loading skeleton, missing art (bundled fallback shown and
  labeled), variant fallback (Day art on matte, labeled), derivative
  load failure, and empty progress. Stamp previews show illustrative
  locked and earned treatments, labeled as samples.
- **Theme:** Day and Night where variants exist; missing Night is shown
  as the fallback treatment with a coverage warning, never implied
  approved.

Where browser preview remains an approximation: font rendering (Fraunces
is not yet bundled in the app), native image decoding and color
management, safe-area insets, text scaling behavior, and scroll physics.
Representative examples are verified on a real mobile build before a
batch rolls out (Batch 7); desktop preview is not proof of native
accessibility or device behavior.

## 5. Examples and API contract

### 5.1 Additive response shape

Current discovery responses carry `image_url`, `image_kind`
(`product` / `category` / `initials`), and `image_provenance` from the
TD-7 resolver. The artwork contract adds one object and changes nothing
existing:

```json
"artwork": {
  "contract_version": 1,
  "theme": "night",
  "scene": {
    "asset_id": 412,
    "version": 3,
    "variant": "night",
    "variant_fallback": null,
    "source": "style_default",
    "derivatives": [
      {"slot_class": "beer_detail_hero", "width": 1170, "height": 900,
       "format": "png", "sha256": "…", "url": "…"}
    ],
    "placement": {"focal_point": {"x": 0.78, "y": 0.5},
                  "scrim": "none", "matte": "none"}
  },
  "foreground": { "…": "same shape, role glassware" }
}
```

Collections gain `artwork.scene` and `artwork.stamp`. The stamp object
is always present and always carries `stamp_source` (`designated` or
`generic_fallback`) and `is_designated`, per the missing-stamp rule in
2.4; there is no null-stamp response and no third state. URLs are opaque to
clients; whether they are signed or CDN URLs is a Batch 4 delivery
decision, not a contract change.

**Old-client compatibility:** `image_url`, `image_kind`, and
`image_provenance` keep their current meaning until Frank approves
deprecation with measured client versions. Old clients ignore `artwork`.
New clients prefer `artwork` and fall back to the legacy fields, then to
bundled fallback. No existing field is repurposed.

**Batching:** resolution is batched per page like the current resolver
(one query set for a page of beers across assignments, versions,
variants, derivatives), never per-card requests. **Caching:** responses
carry asset version and derivative hashes; derivatives are immutable and
cacheable indefinitely, assignment changes produce new version
references, and list responses use normal HTTP caching with short TTLs.
**Failure:** missing or retired art resolves to the next precedence step
or bundled fallback with the source labeled; a resolver error degrades
to legacy image fields rather than failing the catalog response.
**Authorization:** read resolution is public catalog data; all writes
(assignments, publication, rollback) require admin roles through the
existing admin auth, with narrowly privileged database writers per the
batch guardrails. **Rollback:** section 2.6; API-visible effect is the
previous version reference returning, with no client change.

### 5.2 Worked examples

Setup: category `Ale` (id 3), style `American IPA` (id 41) in it, beer
`Example IPA` (id 9001). Published assignments: category scene =
`scene:coast` v2 (Day+Night), style glassware = `glassware:tulip` v1
(transparent), global scene default = `scene:lighthouse` v5,
global glassware default = `glassware:standard-pint` v2.

1. **Beer override.** Beer 9001 gets a published scene override
   `scene:daytona` v1. Resolved scene source `beer_override`, asset
   daytona; foreground still `style_default` tulip. Roles move
   independently.
2. **Style default.** No beer override; style scene default
   `scene:mountain-lake` v1 published. Scene source `style_default`;
   category coast is shadowed, and admin shows the shadowing when
   editing the category assignment.
3. **Category default.** Style scene assignment retired. Scene resolves
   to `category_default` coast v2; foreground unchanged.
4. **Generic fallback.** Beer in a category with no assignments and a
   style with none: scene `global_default` lighthouse, foreground
   `global_default` standard pint. If global defaults are also absent
   (early rollout), both roles resolve to `bundled_fallback` with no
   URLs, and the client renders bundled art.
5. **Collection scene and unique stamp.** Collection `Coastal Classics`
   (id 7) has designated scene `scene:lighthouse` v5 and designated
   stamp `stamp:lighthouse` v2, both published. Publishing
   `stamp:lighthouse` as the designated stamp of another collection is
   refused: the conflict names Coastal Classics. Its stamp in Passport
   resolves `stamp_source: designated`; earned treatment appears only
   when `user_badges` says earned.
6. **Missing asset.** The published style glassware version is retired
   at the asset level. Existing assignment keeps resolving (2.5) until
   replaced; if the assignment itself is retired, foreground falls to
   category, then global, then bundled, each step labeled by source.
   A derivative URL that 404s client-side renders bundled fallback for
   that role only.
7. **Missing stamp.** Collection `New Trail` has a designated scene but
   no stamp assignment. Its stamp resolves to the generic fallback with
   `stamp_source: "generic_fallback"`, `is_designated: false`, neutral
   treatment and a distinguishing label for every user, including one
   who earned the badge; earned status shows as text. When a designated
   stamp is published later, that user immediately sees it in earned
   treatment.
8. **Generic stamp collision.** The hop stamp asset is published in
   `global.stamp.generic`. A reviewer tries to designate it for
   collection `Hop Trail`: publication is refused by the uniqueness
   index, naming the generic slot. Moving the generic slot to the
   anchor stamp first frees the hop stamp for designation. At no point
   do two collections, or a collection and the generic slot, share a
   published stamp asset.
9. **Missing Night variant.** `scene:daytona` v1 has Day only. A Night
   request resolves the same assignment and serves the Day variant with
   `variant_fallback: "day_for_night"`; presentation on a Day matte card
   is the pending visual proposal from 1.5. It does not substitute the
   category coast Night art.
   Admin lists the assignment in the missing-variant coverage queue.

### 5.3 Assignment-revision caching and fallback matrix

A single monotonic **artwork revision** counter increments inside every
publish, retire, and rollback transaction (2.3). Every artwork-bearing
response carries `artwork_revision`. Cache keys for resolved artwork
include the revision, so any publication invalidates resolved-artwork
caches deterministically without enumerating affected beers; derivative
bytes stay immutable and cacheable by hash regardless of revision.
Client revalidation is specified, not left to taste:

- **When:** on app foreground, on each surface load that displays
  artwork, whenever any response carries an `artwork_revision` newer
  than the cached one, and when cached resolved artwork exceeds a
  provisional 24-hour TTL. Revalidation is piggybacked on the surface's
  normal data request where one exists; artwork never triggers a
  standalone polling loop.
- **How:** conditional request using the revision-bearing ETag. A 304
  refreshes the TTL and keeps cached resolution; a 200 replaces it
  atomically per surface, never mixing roles resolved under two
  revisions on one surface. Derivative bytes are immutable and
  hash-addressed, so revalidation moves metadata, not image payloads,
  unless assignments actually changed.
- **Offline:** cached resolved artwork and cached derivatives keep
  rendering with no expiry while offline; missing derivatives fall back
  to bundled art per role. Staleness is unbounded offline by necessity.
  On reconnect, the next surface load revalidates before treating
  cached resolution as current.
- **Failed requests:** a failed revalidation (network error, 5xx)
  keeps serving the last good resolved artwork, retries with backoff
  on later surface loads, and never blanks a surface or drops to
  initials while a previous resolution exists. A derivative that fails
  to load renders bundled fallback for that role only and is retried on
  a later load, not in a tight loop.
- **Freshness promise, qualified:** when the client is online and
  revalidation succeeds, a publication or rollback is visible by the
  second view of an affected surface at the latest
  (stale-while-revalidate bounded to one surface load). Offline or
  failing requests extend staleness until the first successful
  revalidation; the promise bounds client behavior, not network
  availability, and no surface ever shows a mix of two revisions.

Admin preview always resolves at the current revision plus the draft
under review, labeled as such.

Fallback behavior is one matrix for every surface; no surface invents
its own:

| Condition | Scene / foreground | Collection stamp |
|---|---|---|
| No assignment at any precedence step | Bundled fallback, source labeled | Generic fallback stamp, `is_designated: false` |
| Assignment retired | Next precedence step, then bundled | Generic fallback stamp |
| Asset or version retired, assignment still published | Keeps resolving pinned version (2.5) | Keeps resolving designated stamp |
| Derivative missing or load failure client-side | Bundled fallback for that role only; other role unaffected | Generic fallback stamp presentation; earned text state unchanged |
| Resolver error | Legacy `image_*` fields, then bundled; catalog response still succeeds | Generic fallback stamp; collection data still succeeds |
| Night variant missing | Sibling variant, labeled fallback (1.5) | Same, per 1.5 and 3.6 |

In every row the response labels what happened (`source`,
`variant_fallback`, `stamp_source`), surfaces never render blank, and
fallback art is never presented as designated or unique.

## 6. Admin review workflows

### 6.1 Existing paths, traced

Admin review today: discovery candidates are staged, matched, and
decided through `discoveryDecisions.ts` (select/hold/reject with reason
vocabulary, duplicate-pair resolution gating selection, append-only
`discovery_decisions` audit in the same transaction, status-predicate
concurrency guard). Images have their own path (`discoveryImages.ts`,
`imageApprovals.ts`, image queue) writing `beverage_images` decisions and
`image_review_events`. Collections have `collectionAdmin.ts` with
history events. The review queue UI (`ApproveForImport`,
`GuidedImagePanel`, candidate field review) drives these. Artwork review
joins this shape; it does not replace any of it. Content validation,
duplicate review, and historical image decisions are preserved exactly.

### 6.2 Approving a new beer with inherited art

1. Reviewer opens the candidate. Existing validation and duplicate/match
   evidence render as today; selection still requires duplicate
   resolution.
2. The artwork panel shows resolved scene and foreground for the
   candidate's style and category, each labeled with its source
   ("glassware: tulip, from style default American IPA") and previewed
   on the beer card and beer detail surfaces at both widths.
3. Accepting defaults is part of the normal approval action: one
   decision approves content and records that inherited art was shown.
   No per-beer assignment row is created for inherited art.
4. Choosing an override opens a role-compatible picker (published
   assets of the right role only) and previews draft versus inherited.
   What approval records depends on whether a canonical beer exists:
   for an existing beer, approval creates and publishes the override
   assignment in the same audited flow; for a discovery candidate with
   no beer ID yet, approval records an override intent and conversion
   to a published assignment happens only inside the import
   transaction (6.5). Candidate approval alone never publishes an
   assignment. Overrides are deliberate and rare by design.
5. Missing style/category art shows the generic fallback with a warning
   and a link to create the default; it never blocks beer approval
   solely for lack of custom art.
6. Bulk review keeps the same rule: candidates passing content
   validation and artwork rules (inherited or approved override) may
   bulk-approve; conflicts, missing required art, and overrides route to
   focused review with per-item outcomes and no silently skipped
   failures.

### 6.3 Reviewing a collection's scene and stamp

Collection review shows metadata, membership, designated scene, and
designated stamp together, with catalog card, detail, and Passport grid
previews (illustrative locked/earned, adjacent stamps). Recommended
publication gate, for Frank's approval: a collection publishes only with
a designated scene and an exclusive designated stamp, or a recorded
exception (actor, reason) in the event history. Stamp conflicts surface
at draft time as a warning and at publish time as a refusal naming the
owning collection. Sample progress in preview grants no badge and writes
nothing to `user_badges`.

### 6.4 Artwork approval itself

Separate from content approval: staged import (Batch 4), validation of
role, dimensions, alpha, provenance, and derivatives, contextual preview
on every slot the role serves, approve version, publish assignment with
audit. A new version requires review and shows impact (assignments
pinning older versions) before anyone upgrades them. No unapproved
master becomes published; rollback is section 2.6.

### 6.5 Candidate-stage preview and overrides (no canonical beer ID yet)

Discovery candidates have no beer row until import, so beer assignments
cannot reference them. The contract handles the candidate stage
explicitly:

- **Preview:** resolution runs against the candidate's proposed style
  and category (matched catalog rows when matching has resolved them,
  proposed values otherwise), labeled provisional in the UI. Inherited
  art shown is exactly what the imported beer would inherit if style
  and category import as proposed; if matching later changes either,
  preview re-resolves and the change is visible before approval.
- **Override intent:** choosing an override at candidate stage records
  a review intent keyed by candidate ID, role, asset, and version,
  using the existing review-intent mechanism, with actor and timestamp.
  No assignment row exists yet and nothing is published.
- **Import:** the import transaction that creates the beer converts
  each intent into a published beer assignment for the new beer ID, in
  the same transaction, with audit events linking candidate, intent,
  beer, and assignment. Conversion is idempotent by intent ID: a
  retried import cannot create a second assignment.
- **Duplicate resolution:** if the candidate is superseded or merged
  into an existing beer, intents do not transfer automatically. The
  reviewer is shown the intent against the surviving beer and must
  explicitly confirm applying it as an override on that beer, or
  discard it; either choice is audited. Silence never moves art onto a
  different beer.
- **Failed import:** no beer, no assignment, intent retained on the
  candidate in its pre-import state. Retrying import reuses the intent.
  Rejecting or holding the candidate leaves intents recorded but inert;
  they convert only on a successful import.
- **Audit:** intent creation, change, discard, and conversion are
  append-only events in the same pattern as discovery decisions, so the
  full path from candidate preview to published assignment is
  reconstructable.

## 7. TD-7 reconciliation and decisions for Frank

Current TD-7 (status: proposed) sets fallback order: approved product
image, then original category illustration, then initials. The server
resolver implements exactly that, with the category illustration map
still empty. Frank's stated direction is owned digital artwork as the
primary visual language, with reviewed defaults making catalog approval
fast.

**Historical proposal, approved with reconciliation:** Owned artwork is
preferred on redesigned surfaces, with the beer override/style/category/
global/bundled fallback hierarchy. Existing `beverage_images` records
and decisions remain preserved as history, and legacy `image_*` fields
remain available for backward-compatible clients. Provenance and rights
remain required. Exact role-specific order and exceptions follow the
approved TD-7 and the [authoritative plan](Heritage_2.0_Implementation_Plan.md).
Approval does not by itself change live behavior or authorize production
activation.

**Decisions requiring Frank:**

1. Approve the TD-7 replacement above, including historical photo
   handling and legacy field deprecation path.
2. Brewery precedence (1.4): recommendation is brewery art stays on
   brewery surfaces and out of the beer scene chain.
3. Stamp uniqueness scope (2.4): published assignments only, drafts may
   contend; and the collection publication gate (6.3) with recorded
   exceptions.
4. Standard pint treatment: transparent cutout versus matched matte,
   after contextual preview (3.2). Same question for other opaque
   glassware.
5. Day visual treatment approval for the pilot slots; Night direction
   approval later, including the missing-variant matte presentation
   proposed in 1.5, which is not settled until that review.
6. Delivery and cost (Batch 4): signed private delivery versus CDN,
   after actual AWS configuration and cost are verified. Not verified
   by this batch.

## 8. Acceptance criteria and Batch 3 dependencies

This batch is accepted when Frank has reviewed: role/target validity
(1.2), per-role precedence and variant fallback (1.3, 1.5), the brewery
recommendation (1.4), the data model, constraints, and lifecycles (2.2-2.7), slot
specifications with provisional values traced to frames (3), preview
requirements (4), worked examples and API shape (5), review workflows
(6), and the TD-7 proposal with its decision list (7).

Batch 3 (canonical server data foundation) depends on: Frank's
decisions 1-3 above; confirmation of server and admin branch heads and
deployed schema at implementation time; the admin mirror and
narrowly-privileged writer design; and synthetic fixtures derived from
section 5.2. Batch 3 acceptance must additionally demonstrate, on a
disposable database: composite-key ownership and role-compatibility
rejection; two simultaneous first publications producing exactly one
winner, one conflict response, and no partial audit; stamp-uniqueness
arbitration across two collections; lifecycle gates (draft assignment
previewing draft art, publication refusing unapproved asset or version,
retired version still resolving for existing pins); candidate intent
conversion, duplicate non-transfer, and failed-import retention;
artwork-revision increment exactly once per committed publication;
generic-versus-designated stamp collision refusal in both directions;
publish-versus-retire races resolving to exactly one of the two
specified outcomes; multi-row lock acquisition in stable
primary-key order within each lock class; a forced database deadlock
aborting cleanly with a conflict response, no partial audit, and no
automatic retry; and
rollback to a retired version refused, then succeeding after audited
un-retirement. Batch 3 does not depend on final Figma dimensions, delivery
choice, or vault import. Provisional Figma values (slot aspects, hero
heights, stamp sizes, gutters) are rechecked against the colored pilot
frames before Batch 7 mobile integration, and any change updates
section 3 rather than living only in Figma.
