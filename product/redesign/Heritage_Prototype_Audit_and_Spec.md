# Heritage Prototype Audit and Pilot Specification

**Audit date:** 2026-12-10  
**App redesign baseline:** `FrankPizz10/beer-passport` branch `release/2.0`, commit [`349950abbbe7ccb77fd79a4f4f5212cdbd83717f`](https://github.com/FrankPizz10/beer-passport/commit/349950abbbe7ccb77fd79a4f4f5212cdbd83717f)  
**Hub source:** `FrankPizz10/beer-passport-project`, handoff branch `docs/heritage-prototype-agent-handoff`, handoff commit `e33d5bcf66339f6ec9ef68b52d5b1208dac86d97`  
**Figma file:** [BeerPassport — Heritage Prototype](https://www.figma.com/design/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=94-415)  
**Prototype:** [01 · Grayscale clickable flow](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=2-2&starting-point-node-id=2%3A2&show-proto-sidebar=1)  
**Concept:** [Copy of Target - Heritage Primary Flow Concept.png](https://drive.google.com/file/d/1qjnkMmxPpum8CWexDf-zTSdJK9UWgc6t/view)

## Outcome and evidence boundary

The current Figma file could be inspected in Chrome, including both prototype flow starts and the editor’s Prototype panel. Figma MCP file operations (metadata, interaction context, library listing, and read access) returned `INVALID_ARGUMENT`; the editor also displayed the Starter plan tool-call limit. No Figma node was changed. This report is therefore a frame-level repair and build specification, not a claim that the prototype has been repaired or that a color pilot has been committed.

Evidence was recorded from the live Figma Present view and the app source at the pinned release SHA. Prototype Orchard Amber values are placeholders. They do not prove catalog availability, counts, awards, or network behavior. Product truth/handoff statements are kept separate from app-source contract evidence below.

## Existing file map

Figma pages:

1. `01 · Grayscale clickable flow`
2. `02 · Heritage Day + Night proposals`
3. `03 · Editable components`

The existing grayscale file has a main app flow and a separately presented `Collections + badges · grayscale` flow. Main frame names include `00 Login`, `00 Create New Account`, `00 Complete Profile`, `01 Home`, `02 Discover`, `03 Beer Detail · Not tried`, `03 Beer Detail · Tried`, `03 Beer Detail · Load error`, `06 Tried · Saving`, `07 Tried · Saved`, `04 Passport · Tried`, `04 Passport · Tried empty`, `05 Updates · Empty`, `18 All Collections`, `19 Category`, `20 Brewery`, `21 Friends`, `22 Search Users`, `23 Friend Profile`, `24 Profile`, `25 Account`, plus tried-saved recovery variants for Home, Browse, Search, Updates, and Load error. The collection flow contains `15 Your Badges`, `16 Collection Detail · In progress`, and `17 Collection · complete + badge earned`.

The proposal page includes Day/Night Home and Passport art and a collections/badges group. It is not a complete interactive app and its Day Home frame (node `2:484`) is 390 × 844 with fill `#F7F1E5`, which does not match the current app theme contract’s Day canvas `#FAF7F1`. The concept is a visual direction, not evidence of implementation or approval of every screen detail.

## Journey evidence from Chrome

### Main grayscale journey

- Start frame `2:2` is a sign-in screen. Its copy calls the flow a prototype and says collection/badge dependencies are open.
- Home `94:411` → Discover `2:12` was followed using the Home discovery CTA.
- Discover displays an illustrative Orchard search result and explicitly says text entry is not simulated. Result opens Beer Detail `2:17`.
- Beer Detail includes Back, an unavailable-art fallback, Orchard Amber sample facts, and Mark tried. Like, Unlike, Share, and Un-try are absent from this frame.
- Mark tried opens `2:27` Saving. Saving says wait for confirmation, but then auto-advances after a short delay. The prototype has no live service.
- Saved confirmation `2:32` says the beer was saved in this prototype session. View Passport opens `2:42`.
- Passport shows an illustrative session-only Tried row, not a server-backed account.
- Passport’s collections link reaches the separate collection flow at `37:655`. It displays sample progress (2 of 4) and earned/not-yet badges, while also noting illustrative states and server-confirmed award status. Those values are not verified.
- The row’s View action and collection-flow See all transition were not confirmed in the Present walk; mark them unverified and retest after wiring.

### Editor connection evidence

On page 01, selecting Home child `Find a beer` at node `223:327` exposed a Prototype-panel interaction `Click → 24 Profile`. A second Home child with the same visible label, node `266:371`, exposed `Click → 04 Passport · Tried`. These duplicate labels/actions are inconsistent with the intended discovery entry and make the next destination ambiguous. Keep one clearly named Discover CTA linked to `02 Discover`, and label the Tried shortcut separately. Verify every link in the editor after the design is editable again.

## Screen, control, and state matrix

Status key: **Shipped** = source code at pinned release SHA contains the app behavior; **Prototype** = directly observed in current grayscale; **Planned** = requested Heritage redesign or handoff requirement; **Unverified** = contract/deployment/visual wiring not confirmed. Shipped here means present in source, not independently tested against production services.

| Journey / screen | Controls and expected transition | States to represent | Truth / evidence status |
|---|---|---|---|
| Home | Discover CTA → Discover catalog; Continue collection → personal collection detail; Recent Tried card → beer detail; tab bar → Home, Discover, Updates, Passport | Loading/error where data exists; empty/recent; collection preview only from server result | Four tab destinations are shipped. Discover and collection/home content wiring in prototype requires repair; concept’s 12/24 and 50% are illustrative. |
| Discover catalog | Search beer/brewery; browse styles, breweries, collections; result → beer detail; tab bar persists | Initial, query/loading, results, empty, recoverable request error, browse lists | Typed discovery search/browse routes exist in app source. Deployment/server route availability is unverified. Prototype Orchard text entry is not simulated. |
| Beer detail — not tried | Back to source; Mark tried; Like; Share | Loading, loaded; missing beer; transient read error; retry; action pending; mutation error | Beer and user-beer reads exist. Try, Like, Unlike, Un-try upserts/deletion exist in app source. Native Share uses canonical beer URL. |
| Beer detail — tried | Un-try; Unlike; Like if currently unliked; Share; Back to origin | Tried/liked combinations; pending mutation; confirmed; failure retains actual server state | Prototype has only Mark tried in observed not-tried frame. Separate Try/Like semantics are shipped. Do not infer collection membership from try mutation: server ignores `collection_id`. |
| Tried save | Saving indicator; disable duplicate submit; wait for server response | Pending; success; failure/retry; preserved source context | App source uses server mutation and confirmation. Prototype auto-confirms without service; replace automatic timer with explicit prototype transition labelled as simulated, or keep a manual click-through confirmation that does not imply a real response. |
| Tried save recovery | Retry mutation; return to beer detail or source list; no duplicate save | Error copy/action; retry pending; retry success; retry failure | Retry and return-to-source requirements are planned. Current named retry frames exist but were not exercised in Present. |
| Save confirmed | Passport CTA; return to source CTA | Confirmed only after response; no badge/progress claims unless independently returned | Prototype session confirmation is not server confirmation. App code must present success only after server response. |
| Passport — personal | Tabs/filter Tried and Favorites; beer row → detail; collections shortcut → personal collection list; empty state | Loading, populated, empty, partial read failure | Tried and Favorites sources exist. Prototype only showed one illustrative tried item. |
| Passport collections — personal | Collection row → personal collection detail; back returns to Passport | In progress/complete only from verified data; empty and error | Legacy collection routes exist; completion rules and personal completion semantics require server verification. |
| Collection detail | Beer list → beer detail; back to personal collections; progress summary | Loading/error/empty; progress server-confirmed only | Existing collection flow is separate from main flow. Join it with explicit Passport personal collection entry and a Discover catalog entry to all collections. |
| Collection catalog — Discover | Browse all available collections; collection → catalog detail; back to Discover | Loading/results/empty/error | Required distinction from the user’s Passport. Existing All Collections frame exists, but link is not validated. |
| Badges | Earned badge detail and criteria; back to Passport | Server-returned earned only; unearned only if supported by contract; loading/error/empty | Badge read endpoints exist. Award triggers, idempotency, historic rules, and per-collection progress are not established by mobile inventory. No invented confetti/progress. |
| Updates | Open update; mark viewed; tab unread count; back to Updates | Empty, unread, read, read failure | Notification count/read routes exist; semantics for particular events and payload deep links need confirmation. |
| Brewery / category | Browse list/detail, beer rows to beer detail, back to source | Loading/results/empty/error | Screens exist in app inventory; exact backend coverage and all transitions need row-level editor audit. |
| Friends / Search Users / Friend Profile | Search, open profile, add/remove friend or request, back | No result, private profile, pending request, confirmed relation, failure | Friend API exists; a private-profile 202 response can mean follow request. Existing client may discard that distinction; do not show immediate friend-added success without response mapping. |
| Profile / Account | Edit profile, account settings, sign out; auth navigation | Incomplete profile, save, error, signed out | Screens/routes exist in app inventory. Audit controls and exact mutation contracts in a separate journey pass. |
| Login / Create Account / Complete Profile | Submit, validation, recovery, next auth step | Field errors, busy, service error, success route | Screens are present; current Figma start uses illustrative content. Auth provider/error details need direct source-level row audit before final prototype wiring. |
| Update Required | Update action / exit path | Required, supported, unavailable | Frame exists; exact app policy/platform actions need confirmation. |

### Required state transitions for the pilot

1. Discover result → beer detail opened with a **source key** (Discover search, browse style, browse brewery, Home recent, Passport Tried, or collection).
2. Try pending → confirmed success only after response; failure → actionable error with Retry and Return to source/detail. Retry starts a fresh request; it does not advance state by timer.
3. Tried + Like/Unlike are independent. Like and Unlike update only favorite status. Un-try removes Tried status and returns to the previous source context; define how liked state is preserved from actual server response before drawing the confirmation.
4. Share opens the native share sheet in app; prototype may use a labelled share-sheet overlay and close/return affordance.
5. Back preserves query, browse category, and scroll position when feasible; return-to-source is explicit on recovery and confirmation.
6. Passport contains the personal Tried/Favorites and personal collections entry. Discover contains the global collection catalog. The two collection destinations must not share fake personal progress data.
7. Awards and progress display only if returned from verified server contracts. Mark unresolved rows as “contract not verified” in prototype annotations, never as earned/complete.

## Figma repair and build instructions

### Repair grayscale before coloring

1. On page 01 rename the duplicated Home action nodes to `Discover a beer` and `Continue a collection` (or similar visible, distinct action labels). Set Discover CTA → `02 Discover`; collection CTA → personal collection detail, not catalog.
2. Preserve the four app destinations and use labels Home, Discover, Updates, Passport. Add active, inactive, unread badge, and accessibility label variants to tab component.
3. Ensure every beer detail has a source-return destination. Add Like, Unlike, Un-try, and Share controls to both tried and not-tried variants with correct state-specific labels.
4. Replace automatic save timer with manual, clearly labelled prototype transitions: pending → success or error. Wire error Retry → pending; Back to beer and Return to source should be distinct actions.
5. Connect Passport Tried row to beer detail and preserve Passport as return source. Connect Passport personal Collections → personal collection list/detail. Add a separate Discover → All Collections catalog route. Label each entry `Personal` or `Catalog`.
6. Connect every screen’s tab bar and Back control. Audit collection See all, collection item View, and all Retry links in Present.
7. Preserve only server-confirmed values in collection and badge states. Until contracts are verified, use neutral unearned placeholder examples with explicit annotation, or omit the state.

### Heritage foundation page and editable components

Create/normalize semantic color variables, text styles, spacing, radius, and icon slots on page 03. Use Auto Layout and constraints rather than flattened screenshots. Recommended pilot base frame is **390 × 844 pt** (existing proposal device frame), with safe-area status inset 59 pt and home-indicator inset 34 pt as a starting iPhone presentation assumption; verify in target device before final implementation. Bottom tab bar is fixed to safe-area bottom. Main content scrolls vertically between header and tab bar; background/banner art scrolls with content unless the screen explicitly uses a pinned header. Use horizontal scrolling only for category chips/compact collection cards. Keep 16–24 pt page gutters, 8 pt spacing rhythm, touch targets at least 44 × 44 pt, and responsive width constraints. These layout values are **proposed pilot specs**, not measurements of the existing Figma except the 390 × 844 proposal frame.

Token roles should use the current app theme contract documented at app SHA above:

| Token role | Day | Night | Usage |
|---|---|---|---|
| Canvas | `#FAF7F1` | `#081723` | Screen background |
| Surface | `#FFFCF5` | `#142F44` | Cards, sheets |
| Header / primary action | `#142F44` | `#142F44` | Primary button, app header |
| Header text | `#FAF7F1` | `#FAF7F1` | Header on navy |
| Banner | `#081723` | `#142F44` | Hero/banner field |
| Primary text | `#1C2732` | `#FAF7F1` | Titles/body emphasis |
| Supporting text | `#586572` | `#C0C7C8` | Secondary labels |
| Earned decoration | `#D5B06B` | `#EECC70` | Confirmed stamp/badge only |
| Gold linework | `#9E6E18` | `#D5B06B` | Decorative line art |
| Error | `#A6313B` | `#FF9C9C` | Error text/state |
| Success | `#28634C` | `#82C6A2` | Confirmed action state |
| Boundary | `#93846C` | `#65717A` | Dividers/borders |
| Beer amber (decorative) | `#F1A104` | `#F1A104` | Illustration only; never text/status/surface |

Typography: Fraunces for display titles; platform sans (SF on iOS, Roboto on Android) for controls/body. Fraunces is specified but no bundled font asset was confirmed. Preserve accessible contrast and do not use color alone for status. The proposal Day Home fill `#F7F1E5` must be reconciled to the app’s `canvas.day` token.

### Discover → Passport pilot frames

Build editable Day and Night variants for these frames, then use approved patterns for the rest:

- **Discover catalog:** 390 × 844; title and search, optional quick browse chips, curated sections; vertical content scroll; fixed four-tab bar. Separate Loading/Results/Empty/Error components. Beer result image ratio and list-card height should adapt to source art; do not crop the beer title/brand.
- **Beer detail:** same device frame; hero/banner across content width, beer art layered into open left half, lighthouse art on right. Facts and action section in vertical scroll; sticky bottom action only if it does not cover content. Include Mark tried/Tried, Like/Unlike, Share and source Back.
- **Tried saving / recovery:** modal or full page must communicate pending/failure. Retry is enabled only after failure. Return-to-source preserves source. Success illustration/stamp appears only after confirmed mutation; in a prototype label it as simulated.
- **Passport personal:** personal Tried/Favorites summaries and beer rows; explicit Collections section below; fixed tabs. Empty state must not suggest a fake item.
- **Collections catalog/detail:** separate Discover catalog from Passport personal view. Use server-backed progress only; otherwise leave progress/earned variants as annotated contract-pending frames.
- **Share overlay:** native share sheet in app is the real behavior. Figma can represent an overlay and close affordance, annotated “OS share sheet; visual approximation.”

## Asset provenance and placement register

All source assets below were found in the user-provided Google Drive library. Link each file into the Figma component description or asset register and retain its source filename. **Rights/license status is not verified** beyond access to the owner-supplied Drive library. Intrinsic pixel dimensions were not returned by Drive metadata, so do not infer resolution or transparency.

| Asset / source | Drive link | Placement / crop | Fallback and notes |
|---|---|---|---|
| Heritage Primary Flow concept | [PNG](https://drive.google.com/file/d/1qjnkMmxPpum8CWexDf-zTSdJK9UWgc6t/view) | Reference only: Home, Discover, detail, recovery, Passport | Source for visual direction; sample metrics are illustrative, not content data. |
| Day lighthouse banner, “Banner - Lighthouse Coast - Day (Navy on Cream).png” | [PNG](https://drive.google.com/file/d/1npXqwP3TXeSzDWsh45_MzY9ilCAgbBT_/view) | Beer detail full-width hero, cover/contain with lighthouse anchored right; preserve blank left area for pint art | 332,274 bytes; original filename `banner-cream-lighthouse.png`; do not stretch. |
| Night lighthouse banner, “Banner - Lighthouse Coast - Night (Gold on Navy).png” | [PNG](https://drive.google.com/file/d/1TqQX1Q9WIq5k2cFpDyv4taBWBMdUjj3c/view) | Night hero, same anchor/crop as Day | 305,738 bytes; original dimensions not exposed. |
| Standard pint, “Glassware - Standard Pint.png” | [PNG](https://drive.google.com/file/d/1UDlWLItY7KUmobiteljsIgho2TBwAgpv/view) | Beer/detail hero, layered in blank left banner area; contain, center/bottom align | 1,495,792 bytes; preview shows cream/paper backing; transparency not verified. If absent, show neutral outlined pint silhouette and “Beer artwork unavailable.” |
| UI icon set | [Drive folder](https://drive.google.com/drive/folders/11LwSYYpxmobZfB9UVU5FDoYhRvJUP4sm) | 24 px visual size, 44 pt control hit area; use consistent stroke weight | Home [icon](https://drive.google.com/file/d/1f0aNRQiPvbqdF4sAnOr-MqfyWR8LDUJN/view), Search [icon](https://drive.google.com/file/d/1KWElj7xcI31xMEGdqB0q3sB8Zrs0bs7G/view), Compass [icon](https://drive.google.com/file/d/1uc06vl9URQ89HUx2kF3rQxTZPmDszZvN/view), Brewery [icon](https://drive.google.com/file/d/1LJgwS1MnnEjRETpb2d2pKc5YZGOPSoag/view), Heart [icon](https://drive.google.com/file/d/13Hgx9WSgvtNR4qY8HEDSEQno2x7yCR_q/view), Share [icon](https://drive.google.com/file/d/16oEYfsC0g730GaAtAJJYGP02HfK_Q9n6/view), Check [icon](https://drive.google.com/file/d/1YwQj0HmTZEi5f-w08DnkQ_N1T41H8YkH/view), Bookmark [icon](https://drive.google.com/file/d/1qf5CHK5kvuEsSED4v9V-Vt0pjkChgMJ_/view), Person [icon](https://drive.google.com/file/d/1yzqO5VIgDPYNYl4007WCvbo0eh3wf1tK/view), Refresh [icon](https://drive.google.com/file/d/1m2De5GDqBBPqb-jMg5oJ5cfHXSImJQez/view). |
| Passport covers and stamps | [Drive folder](https://drive.google.com/drive/folders/16-H3_E8ut0S2Y1KoMqr0YOsF6m1Vy5gt) | Passport cover art is decorative only; stamp overlays only for server-confirmed Tried/award states. Use contain, preserve border and aspect ratio. | Day cover A Navy Hop [PNG](https://drive.google.com/file/d/1hFtQc7IYgNOaOtSSMdvUzanw5pjaNOIJ/view); cover B Navy Lighthouse [PNG](https://drive.google.com/file/d/1-hhlbZjqy3qoDEZ4k8BWbnHTDTEmKkVG/view); cover C Cream Hop [PNG](https://drive.google.com/file/d/1w1N1anNCZpDMhXRWNyTpHFTFHcWTaIfi/view); cover D Navy Eagle Seal [PNG](https://drive.google.com/file/d/1g1gKxLXlIDwH70xrtnAmL7gRbH1GZ3tJ/view); 12-stamp Day sheet [PNG](https://drive.google.com/file/d/19dfwB1jK0Y9dxi8MGXJ_lx9hTPwP1lGJ/view); Lighthouse stamp [PNG](https://drive.google.com/file/d/1iluDXHNiTUcHz9q1umG8oAE2nlpxbwbv/view); Hop stamp [PNG](https://drive.google.com/file/d/1Pzr4BZfW0r1-ycg5080r1ri7h76A2gFd/view); Mountain stamp [PNG](https://drive.google.com/file/d/164UqKszKSwsh2QNdbgdCFV1RQv2vxBW6/view); Night stamp sheet [PNG](https://drive.google.com/file/d/119XNunkKu59vj7ho6D3BZ_2vGa2OMnV2/view). |
| Passport spread assets | [Drive folder](https://drive.google.com/drive/folders/16-H3_E8ut0S2Y1KoMqr0YOsF6m1Vy5gt) | Optional later journey, not required for Discover→Passport pilot | Day stamp grid [PNG](https://drive.google.com/file/d/1AwlJndCCroV_U7Pvs4NgMGm3yw2s7TEC/view); Day US map [PNG](https://drive.google.com/file/d/1pPY7zakvanqr256zqKKezknfcgdOd2im/view). |

## Contract and product-decision ledger

- **Try / Like / Unlike / Un-try:** typed app mutations exist. User-beer upsert and delete are explicit actions. Confirm UI only after response; maintain separate tried and liked state.
- **Beer detail:** typed beer and user status reads exist; distinguish no user row (not tried) from read failure.
- **Passport Tried/Favorites:** existing endpoint families are read by the app. Show returned state only.
- **Search/browse:** typed discovery endpoints are in app source. Confirm route deployment before treating results as production-available.
- **Share:** app invokes the native share sheet with a canonical beer URL; web landing is not part of this visual audit.
- **Collections:** legacy collection endpoint family exists. Completion rules, personal-vs-catalog semantics, and exact per-collection progress need confirmation.
- **Badges:** user badge reads exist. Award triggers, idempotency, historical criteria, and badge progress guarantees are unverified. Never draw an award based solely on a local action.
- **Friends:** private profile may return a follow request state (202); client status mapping needs confirmation before visual “Added” success.
- **Updates:** notification count/view endpoints exist, while event semantics and destination mapping need follow-up.
- **No want-to-try endpoint or rating/review contract** was identified in the audited mobile inventory. Do not introduce those as shipped behavior.
- **Theme:** current app docs describe approved semantic Day/Night tokens, but this Figma proposal page has stale values. Align proposal to the current app theme and confirm Fraunces availability before production.

## QA record and remaining work

**Completed evidence checks:** pinned app SHA on GitHub; read handoff and hub source docs; read app source/theme docs; opened the concept and source artwork in Drive; walked main grayscale Home→Discover→detail→save→Passport; entered collection/badges flow; inspected actual editor prototype destinations for the duplicated Home actions.

**Not verified:** no Figma edits saved; no complete editor audit of every inventory screen; no visual regression walk after repairs; no mobile implementation checks; collection `See all` and row `View` destinations remain unconfirmed; no live backend/deployed service interaction; artwork intrinsic dimensions/transparency/license; precise safe-area values on target devices. No invented claim should imply these checks passed.

**Review sequence for Frank:** review the frame-level repair plan and the proposed Day/Night Discover→Passport pilot patterns; approve or revise the semantic use of passport stamps and cover art. After approval, apply the pattern to remaining journeys in handoff/roadmap order: account/auth, Updates, brewery/category browse, friends/social, profile/account settings, then system/update-required states. Keep each future PR against app `release/2.0`; this hub specification PR targets the hub repo’s default documentation branch.

## Source references

- [Heritage Prototype reconciliation and redesign handoff](https://github.com/FrankPizz10/beer-passport-project/blob/docs/heritage-prototype-agent-handoff/product/redesign/Heritage_Prototype_Agent_Handoff.md)
- [Product truth and core flows](https://github.com/FrankPizz10/beer-passport-project/blob/docs/heritage-prototype-agent-handoff/product/redesign/BeerPassport_Product_Truth_and_Core_Flows.md)
- [Roadmap](https://github.com/FrankPizz10/beer-passport-project/blob/main/ROADMAP.md)
- [Current state](https://github.com/FrankPizz10/beer-passport-project/blob/main/CURRENT_STATE.md)
- [App Heritage theme contract at pinned release](https://github.com/FrankPizz10/beer-passport/blob/release/2.0/docs/heritage-theme.md)
