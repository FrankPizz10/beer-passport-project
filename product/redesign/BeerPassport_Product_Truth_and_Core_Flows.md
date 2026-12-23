# BeerPassport Product Truth and Core Flows

**Status:** Source-checked design input; not a final UX specification  
**Prepared:** December 7, 2026  
> **Authority update (2026-12-23):** This source-checked product truth remains historical evidence. Active tabs are Home, Discover, Updates, Passport under amended DEC-006; use the [authoritative Heritage plan](Heritage_2.0_Implementation_Plan.md), [DEC-009](../../decisions/009-heritage-flat-duotone-artwork-and-avatars.md), and [flat duotone design standard](Heritage_Flat_Duotone_Design_Standard.md). Earlier Activity labels, Favorites terminology, three-tab comparison, palette proposals, and unapproved artwork directions below are not current requirements.

**Design direction:** Heritage Passport selected by the CTO; exact tokens remain open for calibration. Navigation is approved in DEC-006.
**Scope:** App/backend capability map and the first product journeys. No app source files were edited for this design work.

## Decision record

- **Visual direction selected:** Heritage Passport—navy/cream travel-passport character, with earned gold and a restrained modern layout. Muse recommended this direction; the CTO selected it and approved proceeding (“I REALLY like the heritage passport go in this direction”).
- **Primary-flow concept received positively:** The five-screen Home → Discover → Beer detail → Recovery → Passport saved concept was met with “looks great.” Treat it as a direction-setting reference, not a screen-by-screen implementation signoff.
- **Still unapproved:** Exact hex values, fonts, component specs, bottom-tab labels/order, whether collections are a tab, social visibility defaults, and any new data/API contract.
- **Generated references:** [Three visual directions](https://drive.google.com/file/d/1fw3yG04gymrohpS3WlV0QP7wEWTvLRVe/view?usp=drivesdk) and [Heritage core-flow storyboard](https://drive.google.com/file/d/1LMPvs_MWHFYLbQYUfuNorH8K8gdLx0Ig/view?usp=drivesdk). Generated sample names, counts, descriptions, and progress are fictitious; do not ship them or infer real API support from the images.

## Evidence labels

- **Verified in app source/docs:** Present in the checked-out mobile branch/docs. This proves the mobile contract or implementation is represented there; it does not alone prove the live backend deployment or production data behavior.
- **In merged PR #63:** Present in the mobile app's `release/2.0` branch after merge commit `4612e50d4d2e512a2970e8c061f83dc479cedbe6`.
- **Needs server confirmation:** Client docs or legacy screens point to an API, but response semantics, current server implementation, privacy behavior, or production deployment must be checked before committing a final screen.
- **Not found in audited inventory:** No supporting endpoint/data flow was found in the mobile API inventory. Treat as unavailable for the first release unless a source check proves otherwise.
- **Design proposal:** An interaction/visual idea, not an existing app capability.

## Product truth map

| User capability | Evidence found | Design treatment now | Verification gap / dependency |
|---|---|---|---|
| Search beer, brewery, or style | V2 `GET /api/v1/discovery/search` and `GET /api/v1/discovery/browse` are in `docs/api-and-data.md`; merged PR #63 wires typed paginated search and browse shelves. | Core Discover path. Make results rank, show missing images gracefully, and preserve a clear route to Beer detail. | Confirm current server route and deployed availability before release. |
| Read beer detail and the user’s Tried/Liked row | Typed `GET /api/beers/:id`, `GET /api/userbeer/:beer_id`; 404 for user beer means “not tried.” BeerScreen consumes `useBeer`/`useUserBeer`. | Keep detail as the reliable Tried destination. Distinguish detail-read failure from user-state-read failure. | BeerScreen still has legacy collection fetches. Friendly copy and context-preserving navigation are design work. |
| Mark Tried, Like, un-like, or un-try | Typed `POST /api/userbeers/` upsert and `DELETE /api/userbeers/:beer_id`; PR #63 keeps detail logging. | Save only on explicit action. Celebrate after server success; show a recoverable mutation error and do not fabricate progress. | `collection_id` is sent but ignored by the server (D5 in API docs). Do not promise per-collection attribution through this mutation. |
| See Tried and Favorites | Legacy `/api/triedbeers/:userId` and `/api/likedbeers/:userId`; merged PR #63 redesigns Passport with Tried/Favorites switch and totals. | Passport’s personal history is a P1. The visual stamp can be the presentation of a confirmed Tried entry. | List endpoints remain legacy; loading/error behavior and pagination need validation for large histories. |
| Read collections and membership | Legacy reads for collection list, detail, beers, and beer membership appear in API inventory and existing screens. | Design list/detail as the path to a beer and its detail. Keep criteria readable. | Reads are legacy and current screens do not demonstrate resilient loading/error states. Collection completion rules need server confirmation. |
| See earned badges | User badge read endpoints and completed badge count are in the API inventory; `YourBadgesScreen` and hooks exist. | Show earned stamps/badges only from server-confirmed records. | Exact award triggers, idempotency, historic definitions, and per-collection progress are not proven by the mobile inventory. Avoid inventing completion counts or a new award. |
| View friends and profiles | Friend list/status/add/remove, user profile, tried/liked lists, and badges are in the API inventory and app screens. | Existing profile and friend capabilities should remain reachable during redesign. | Private account add can return 202 with a follow request; legacy `addFriend` discards this state (D6). Fix/verify before drawing “friend added” as immediate success. |
| Friend activity feed | Notifications list/unviewed/view endpoints exist. No distinct ranked/chronological friend activity-feed endpoint was found in the audited inventory. | Do not promise an activity feed in P1. Preserve the existing Activity/Notifications destination pending a product and API review. | Notification event types, privacy filtering, ordering, and deduplication need server verification. |
| Save “Want to try” | No dedicated save-for-later endpoint/state found in the audited inventory. | Keep as a future idea; do not label Like as Want-to-Try (they are different intents). | Requires a reviewed data model and API contract. |
| Tasting notes / written reviews / star ratings | Not present in the audited endpoint inventory for the P1 app flows. | Do not include writing, rating, or review screens in the first prototype. | Requires capability and privacy review before consideration. |
| Barcode/venue/location recommendations | No barcode-match or nearby-venue flow found. UPC schema type drift exists; data coverage is unknown. | Defer. These are not prerequisites for the enjoyable core loop. | Catalog UPC coverage, location policy, providers, price, and server capabilities are unknown. |
| Share beer links | BeerScreen has a native share sheet for a canonical beer URL; app deep link parser handles beer/collection routes. | Optional share after a successful log, never blocking it. | Web collection share landing page is absent per `docs/deep-links.md`; no claim that a collection link has a useful fallback. |
| Push notifications | Device token endpoint exists; Notifications APIs/screens exist. | Keep settings/permission asks separate from first-run logging; avoid unsolicited campaigns. | Token registration lifecycle and friend-event meaning are unresolved; no push expansion in P1. |

## Proposed navigation recommendation (not yet approved)

Merged PR #63 retains four tabs labeled **Home, Discover, Activity, Passport**. The Heritage storyboard intentionally used only Home, Discover, Passport as a visual mock and hid Activity; it does not supersede that current app evidence.

**Recommendation:** Keep four primary destinations for the first redesign slice—Home, Discover, Activity (existing Notifications), Passport—and make Profile/Settings reachable through a stable header action. Keep Collections browsable from Discover and Passport until usage evidence justifies a dedicated tab. Do not replace Activity with a Friends feed before a feed endpoint and privacy semantics are verified.

This avoids dropping current notification access and avoids promising social-feed behavior the audited API does not show. CTO approval of this IA is still required before tab/navigation code changes.

## Core journeys and screen states

### 1. Find and record a beer (first-session P1)

```mermaid
flowchart TD
  A[Open app / sign in] --> B[Home: Discover beer]
  B --> C[Discover: browse or search name, brewery, style]
  C --> D{Results?}
  D -->|Yes| E[Ranked results]
  D -->|No| F[Helpful no-results state: change query or filters]
  C --> G{Browse/search request fails?}
  G -->|Yes| H[Explain + Retry; keep search/filter context]
  E --> I[Beer detail]
  I --> J{Beer + Tried/Liked reads available?}
  J -->|No| K[Contextual detail recovery; Retry or return to results]
  J -->|Yes| L[Mark Tried]
  L --> M{Server save succeeds?}
  M -->|No| N[Keep state unchanged; show mutation error and retry action]
  M -->|Yes| O[Confirm passport entry]
  O --> P[Refetch passport and collection/badge summaries]
```

**Rules:** Search queries stay out of analytics payloads. Logging is explicit. No “saved” stamp before server success. If the beer detail cannot load, retain the prior results route when navigation state allows it; otherwise provide a clear retry and stable back affordance. Do not imply offline logging unless an offline queue is deliberately designed and supported.

### 2. Recover from the supplied Beer detail error

The CTO screenshot shows the existing generic connection message and Retry button with a large unused region. Current `BeerScreen.tsx` already has a loading state, recoverable read-error branch and `refetch` retry; this is not a missing retry feature. The design opportunity is clarity, hierarchy, and making the recovery route feel deliberate.

**Proposed screen copy (subject to copy review):**

- Heading: **We couldn’t load this beer**
- Supporting text: **Check your connection and try again.**
- Primary action: **Retry**
- Secondary action: **Back to results**
- Keep a small original line illustration and the app’s normal header/navigation. Do not fabricate the beer name or facts if the detail request failed.

If the Beer request fails while the user-state request succeeds (or vice versa), present only the part that is safe and useful; never let a user-state failure be mistaken for “not tried.” Confirm this against the typed query states when implementing.

### 3. Return to a collection

```mermaid
flowchart TD
  A[Home or Passport] --> B[Open collection list/detail]
  B --> C[Show verified rule and item list]
  C --> D[Open an eligible beer]
  D --> E[Mark Tried using existing beer flow]
  E --> F[Server confirms mutation]
  F --> G[Refresh collection/badge data]
  G --> H{A durable earned badge is returned?}
  H -->|Yes| I[Show restrained stamp celebration]
  H -->|No / unknown| J[Show updated verified state only; no completion claim]
```

Per-collection progress and award semantics must be verified against the server before the completion ceremony is treated as ready for build.

## Screen inventory for the next prototype

| Screen or state | Required content | Key decision / constraint |
|---|---|---|
| Home | Welcome, one Discover action, one return/progress card if supported, recent earned highlights only when available | Preserve easy Activity and Profile access. Avoid ranking/recommendation claims until data rules are clear. |
| Discover browse | Search input, existing browse shelves/filters, empty/error states | Use the V2 endpoint implemented in merged PR #63; the collection shelf must be backed by existing collection data. |
| Discover results | Name, brewery, style, ABV only when present, image/fallback, open detail | Server ranking/pagination; no client-wide catalog download as the primary search path. |
| Beer detail | Name, known metadata, collection membership only if loaded, Try/Like and share | Existing BeerScreen is the write destination. Don’t add notes or saved-for-later in P1. |
| Beer detail error | Calm illustration, explanatory copy, retry, back route | Responds to screenshot evidence; do not lose search context when navigable. |
| Tried success | Stamp-like feedback after confirmed save; route to Passport | Use server response and refetch; no client-awarded badge. |
| Passport | Tried and Favorites, counts/list and empty/error states | Badge/collection progress appear only where backed by verified reads. |
| Collection list/detail | Title, descriptive rule if verified, linked beers, loading/error | Existing endpoints are legacy; do not imply qualification rules absent evidence. |
| Activity / Notifications | Current notification events and count behavior | Retain destination. Rework as a social feed only after endpoint/privacy review. |

## Affordable design and delivery setup

- **Design file:** Penpot is the cost-first prototype tool; Figma Starter is an alternative if it makes review easier. Follow the [Clickable Prototype Build Packet](https://docs.google.com/document/d/1CT_pdCfKam52ICE2WjGi_Gb85Ex3oRwK/edit) for page setup, the screen/state recipe, prototype links, review passes, and QA checklist.
- **Implementation handoff:** Use the [Implementation Work Packets](https://docs.google.com/document/d/1Etgmlv0-fXGjHea94oJ4RQc_0C59dMpU/edit) for the PR sequence, measurable acceptance criteria, backend gates, and low-cost tooling recommendation.
- **Source of truth:** Drive contains the signed-off plan, decision log, and this capability map. GitHub project hub/mobile repo remain the engineering evidence and implementation workflow.
- **Mockup discipline:** Generated image boards are inspiration, not a source of shipped art or API contracts. Build the final click-through prototype from the exact verified screen inventory and use anonymized/fictitious sample records clearly labeled.
- **No new paid services:** no paid data/image/recommendation/search vendors; use existing app/API services and volunteer prototype testers.

## Heritage token sheet — proposal for review

These are a measured proposal derived from the concept board, not implemented or CTO-approved component tokens. Approximate contrast ratios below use the WCAG relative-luminance formula. WCAG 2.2 AA calls for 4.5:1 for normal text and 3:1 for large text; final screens still need visual/device checks. [W3C WCAG 2.2, Contrast Minimum](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)

| Semantic role | Proposed color | Intended use | Approx. contrast |
|---|---|---|---|
| `canvas` | `#F7F1E5` | Warm paper screen background | — |
| `surface` | `#FFFCF5` | Cards and raised paper surfaces | — |
| `inkStrong` | `#102B45` | Header, primary action, structural emphasis | 12.84:1 cream text on navy |
| `textPrimary` | `#1C2732` | Main text on paper | 13.47:1 on cream; 14.79:1 on surface |
| `textSecondary` | `#586572` | Supporting text on paper | 5.30:1 on cream; 5.82:1 on surface |
| `rewardGold` | `#D7B56D` | Earned stamp/badge details; high-light accent on navy | 7.38:1 navy on gold; gold on cream is 1.74:1, decorative use only on paper |
| `error` | `#A6313B` | Error text/icon on paper | 5.98:1 on cream |
| `success` | `#28634C` | Success text/icon on paper | 6.27:1 on cream |
| `borderSubtle` | `#D8CCB4` (starting estimate) | Quiet card boundaries only | Only 1.41:1 against cream; too faint to define cards by itself |

**Typography proposal:** Fraunces semibold for a small number of display headings; platform system sans for body, metadata, and controls. This avoids a runtime font service or a new vendor API. If device samples look inconsistent, package a locally bundled, appropriately licensed font instead. Never use a decorative serif for dense labels or functional control text.

**Muse design critique and refinements:** Muse endorsed the palette’s direction and confirmed the text pairs pass AA, with several concrete adjustments. Do not put gold text/icons on cream or rely on gold alone to indicate an earned state. Render an earned stamp with a gold fill and navy mark/label (7.38:1), plus explicit “Earned” text; show “Not yet” with an outlined paper treatment and label; show “Locked” with a lock icon and a verified unlock rule. State must remain understandable without color. Keep secondary text at least 13 px in the prototype and check platform text scaling. Cream and surface differ by only 1.10:1, so separate cards with a deliberate layout and a stronger tested boundary, not shadow alone; the current proposed border is also too faint to carry this job. Keep visible focus/selection treatment distinct from decorative rules.

**Home and Passport must have different jobs:** Home is the action/re-entry surface—one clear Discover action and at most one verified “continue” prompt. Passport is the durable personal record—Tried/Favorites history, collections, and earned awards. Avoid duplicating the same progress card/list on both screens. In the first prototype, compare the four-tab recommendation with a three-tab option only if Home still has a distinct, testable purpose. The three-tab image is illustrative and does not override the current four-tab route inventory.

**Appearance handling:** The app currently follows the device appearance setting, while its dark theme values are placeholders. A light-only Heritage proposal is therefore incomplete for the current app behavior. Add a “Heritage Night” token page to the design file as a separate proposal and review it alongside the light palette; do not infer its approval or implement it before the CTO chooses the appearance behavior. Keep earned gold paired with dark ink (7.38:1) and verify every dark-surface text/control pairing before approval. For the prototype, explicitly show light and dark variants or label the dark state as pending; do not silently present the light palette as complete.

**Interaction proposal:** Navy primary buttons use cream text; earned gold is a small celebratory accent, never the primary general-action color or a gold-on-cream label. Use explicit labels/icons for earned, not-yet, and locked states. Use a stamp/check animation only after the server confirms the Tried save; provide a reduced-motion/static confirmation. Keep tap targets and system text scaling intact. Exact token approval is the next design gate.

## Next design work and gates

1. Convert the first-session flow and error recovery into the clickable prototype described in the [Build Packet](https://docs.google.com/document/d/1CT_pdCfKam52ICE2WjGi_Gb85Ex3oRwK/edit). **Artifact:** linked low-fi success/recovery paths in Penpot or Figma. **Gate:** CTO reviews flow order, navigation, and recovery copy.
2. Review Heritage Passport light and Heritage Night proposals. **Artifact:** named color roles, a contrast worksheet, type pairing, visible card/focus treatments, and earned/not-yet/locked stamp states. **Gate:** CTO approves appearance behavior and exact values; none are in app code yet.
3. Decide navigation from current route inventory. **Recommendation:** retain Home, Discover, Activity, Passport for now. **Gate:** CTO explicitly approves any tab/order changes.
4. Cross-check collection awards, friend privacy, and API behavior with server source before finalizing those screens. **Artifact:** dependency checklist attached to the design file.
5. Run quick hallway tests on first-log and recovery. Then issue small, bounded implementation packets. **Gate:** no app implementation expands beyond the approved direction and screens.

## Source evidence

- Mobile API/client and endpoint inventory: [docs/api-and-data.md](https://github.com/FrankPizz10/beer-passport/blob/release/2.0/docs/api-and-data.md)
- Mobile beer detail and Tried/Liked actions: [BeerScreen.tsx](https://github.com/FrankPizz10/beer-passport/blob/release/2.0/features/catalog/BeerScreen.tsx)
- Current redesign baseline: [PR #63](https://github.com/FrankPizz10/beer-passport/pull/63), merged to `release/2.0` at `4612e50d4d2e512a2970e8c061f83dc479cedbe6`.
- Deep-link support and remaining web fallback gap: [docs/deep-links.md](https://github.com/FrankPizz10/beer-passport/blob/release/2.0/docs/deep-links.md)
- Project-hub current state: [CURRENT_STATE.md](https://github.com/FrankPizz10/beer-passport-project/blob/main/CURRENT_STATE.md)
- Project-hub roadmap: [ROADMAP.md](https://github.com/FrankPizz10/beer-passport-project/blob/main/ROADMAP.md)

