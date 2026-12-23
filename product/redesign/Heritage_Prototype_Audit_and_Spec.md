# Heritage Prototype Audit and Pilot Specification

> **Historical evidence note (2026-12-23):** This audit predates the approved flat duotone art direction and amended Updates tab label. Preserve it as source/prototype evidence; do not use its Activity/Updates or detailed art recommendations as current requirements. Follow [DEC-006/009](../../LAUNCH_DECISIONS.md), the [Heritage implementation plan](Heritage_2.0_Implementation_Plan.md), and [flat duotone design standard](Heritage_Flat_Duotone_Design_Standard.md). D1 Mobile #98 uses Activity in code and needs the separately tracked label follow-up.

**Audit date:** 2026-12-10  
**App redesign baseline:** `FrankPizz10/beer-passport` branch `release/2.0`, originally audited at [`349950abbbe7ccb77fd79a4f4f5212cdbd83717f`](https://github.com/FrankPizz10/beer-passport/commit/349950abbbe7ccb77fd79a4f4f5212cdbd83717f); current source rechecked at [`639d747649de342a7eef15b4f37734a30ddf4f5f`](https://github.com/FrankPizz10/beer-passport/commit/639d747649de342a7eef15b4f37734a30ddf4f5f)  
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


## 2026-12-10 continuation — Figma edits and current review state

**App baseline rechecked:** mobile `release/2.0` is pinned at `349950abbbe7ccb77fd79a4f4f5212cdbd83717f`. All behavior below is source-at-SHA evidence unless explicitly marked as Present observation. The user confirmed `release/2.0` is the redesign branch and all app PRs target it; the current artifact is hub documentation PR #36, so it remains on the hub repo's documentation branch and is not merged.

### Clickable artifact links

- [Figma editor — Heritage Prototype](https://www.figma.com/design/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-2387)
- [01 · Grayscale repaired working copy — Present](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-935&starting-point-node-id=302%3A935&show-proto-sidebar=1)
- [03 · Heritage interactive pilot — Present](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-2387&page-id=302%3A1737&starting-point-node-id=302%3A1738&show-proto-sidebar=1)
- [02 · Heritage color pilot — static proposal reference](https://www.figma.com/design/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-484)

The original grayscale page and original color proposal page were left in place. Two duplicate work pages were made for reversible edits. In the repaired grayscale copy, the second Home action whose visible label is “See your badges” but whose component instance name was “Find a beer” now routes to `15 Your Badges`; Present was used to confirm that screen, and its Back control returned Home. The duplicate action is no longer routed into Passport Tried. The copied Passport frame title/section names now say “My collections & badges,” “My collections,” and “My badges.” One copied Passport note now says progress and earned badges must use server-confirmed responses.

The interactive pilot is a copy of the repaired flow. The root frame fill for Discover, all three Beer Detail variants, Tried Saving, Tried Saved, Passport Tried, Passport Tried Empty, Your Badges, in-progress Collection Detail, and complete Collection Detail is `#FAF7F1`. These remain editable 390 × 844 frames; existing clipping is on. The copied Home remains 390 × 1125 and therefore scrolls; it has not yet been normalized to the device-height pilot. The canvas fill is the only applied color treatment on the interactive page: its text/cards/buttons remain grayscale, it does not yet place the lighthouse/pint art, and it is **not a complete Heritage color pilot**. Present opens the main flow at sign-in, with a separate collection flow; an entry-at-Discover start was not added. Do not treat this as an approved design or a release-ready handoff.

### Updated row-level screen/control/state matrix

Evidence labels: **SRC** = app source at pinned SHA; **PRES** = directly clicked/observed in Figma Present; **EDIT** = editor connection or editable frame inspection; **REQ** = handoff/product requirement only; **OPEN** = not verified. “Simulated” means a visual prototype branch, never a live backend response.

| ID | Surface / control or state | Expected destination / effect | Evidence / disposition |
|---|---|---|---|
| H-01 | Home: Find a beer / Discover CTA | Discover catalog; preserve tab navigation | EDIT: duplicate visible action was found; one action correctly targets Discover. PRES: Home → Discover was walked in original flow. |
| H-02 | Home: See your badges / collection shortcut | Personal Passport collection/badge view | EDIT: copied action routes to Your Badges and was renamed at screen level; PRES: tapped and saw Your Badges, Back returned Home. Destination semantics still need Frank review because that button's copy says badges, while screen combines both. |
| H-03 | Home: tab Home | Home root | SRC: four-root tab navigator. OPEN: every tab instance not retested. |
| H-04 | Home: tab Discover | Discover | SRC. REQ: persist query/category and tab state where feasible. |
| H-05 | Home: tab Activity, proposed visible label Updates | Notifications/activity | SRC: Activity route; user-facing rename is a proposal from product packet, not release parity. |
| H-06 | Home: tab Passport | personal Tried/Favorites/collections | SRC. |
| H-07 | Home: profile/account control | Profile then Account | SRC route inventory; individual Present target OPEN. |
| D-01 | Discover: query entry and submit | typed beer/brewery/style search | SRC: typed discovery/search UI and API path. PRES: Orchard text is static and text entry is not simulated. |
| D-02 | Discover: clear query | clear query and return to browse results | REQ based on packet; exact release control behavior OPEN. |
| D-03 | Discover: style/category row | Category; return to Discover | SRC: Category route. Exact browse shelf linkage OPEN. |
| D-04 | Discover: brewery row | Brewery; return to Discover | SRC: Brewery route. Exact browse shelf linkage OPEN. |
| D-05 | Discover: beer result | shared Beer detail, source=Discover search/browse | PRES: Orchard sample result opened detail in original grayscale. Release detail uses `Beer` route. |
| D-06 | Discover: Explore all collections | All Collections catalog view | SRC: AllCollections screen/route; REQ: distinct global catalog. Prototype link after copied edits OPEN. |
| D-07 | Discover: catalog collection row | shared Collection detail, source=Discover catalog | SRC: Collection route. Collection row/See all prototype wiring OPEN. |
| D-08 | Discover: query loading / empty / request error | retain query; retry or edit/browse | SRC has request/query states; frame-by-frame parity and Present destinations OPEN. |
| B-01 | Beer detail: Back | Return to exact source surface/context | SRC: navigation goBack. Search/query and scroll restoration OPEN. |
| B-02 | Beer detail: Mark tried (not tried) | userbeer upsert; success only after response | SRC: setUserBeer; sample is not connected to server. |
| B-03 | Beer detail: pending tried write | disable duplicate action; wait | SRC: mutation pending/loading. Figma Saving auto-advances without a request and is simulation only (EDIT/PRES). |
| B-04 | Beer detail: confirmed tried | show Tried / confirmation, then Passport or source return | SRC: confirmation gated by mutation success. Prototype confirmation is illustrative, not server-confirmed. |
| B-05 | Beer detail: Like | upsert liked=true | SRC: Like action and top bookmark affordance. Separate Tried intention retained. |
| B-06 | Beer detail: Unlike | upsert liked=false | SRC: unlike action at both top bookmark and action area. |
| B-07 | Beer detail: remove from Tried | delete userbeer row | SRC: Tried button becomes remove action. Whether liked state survives removal is not established by the delete semantics; proposed behavior needs contract review. |
| B-08 | Beer detail: Share | OS share sheet with canonical beer URL | SRC: React Native Share; Figma needs annotated visual overlay. Prototype control absent in observed frame. |
| B-09 | Beer detail: beer read pending | skeleton/status; keep Back | SRC hook state. Exact prototype state destination OPEN. |
| B-10 | Beer detail: beer read failure / Retry | refetch beer; preserve source | SRC Retry control and refetch. Figma Load error frame exists; Present retry not exercised. |
| B-11 | Beer detail: user status read failure / Retry | refetch Tried/Liked state separately from beer | SRC separate userBeer query and retry. Distinct Figma branch is required; not verified. |
| S-01 | Tried Saving | simulated pending branch, no timed success claim | EDIT: copied frame exists; original prototype auto-advances. Must replace timer or visibly label simulation; not repaired yet. |
| S-02 | Tried save success | show only when simulated/confirmed; offer View Passport and Return to source | SRC confirmation after successful mutation. Prototype link to Passport observed; return-to-source action not verified. |
| S-03 | Tried save definitive failure | retry mutation or return to detail/source | REQ; mutation error is shown in BeerScreen source. Figma retry variant exists but retry/back links OPEN. |
| S-04 | Tried save ambiguous timeout | check Passport before retry to avoid duplicate; do not claim success/failure | REQ from clickable packet; mobile reconciliation flow not verified. Proposed; no production contract proof. |
| P-01 | Passport Tried/Favorites selector | switch between separate lists | SRC: local selector and distinct tried/liked queries. |
| P-02 | Passport beer row | shared Beer detail, source=Passport | SRC. Back-to-Passport via stack expected; PRES not re-run. |
| P-03 | Passport list pending/error/retry/empty | preserve selected segment; retry only failed query | SRC query/profile states. Figma empty frame exists; individual states OPEN. |
| P-04 | Passport personal collections | In-progress and Not-started under My collections | SRC at pinned SHA: collections list combined with badge records; no badge row means Not-started only after both reads succeed. |
| P-05 | Passport earned badges | earned server-returned items under My badges | SRC: only `earned` records; don't represent Not-yet as an earned badge. |
| P-06 | Passport collection/badge reads loading/error/retry | distinguish failed read from no progress | SRC: explicit pending and retry cards. Figma variants and click destinations OPEN. |
| C-01 | Discover all-collections catalog | global collection browse, no personal progress implied | SRC route. Separate from Passport personal collections; exact catalog contents require API verification. |
| C-02 | Passport collection row | personal collection detail; Back→Passport | SRC callback from PassportCollectionsSections. Prototype route OPEN. |
| C-03 | Collection detail beer row | shared Beer detail; Back→collection | SRC route inventory. Return source preservation OPEN. |
| C-04 | Collection progress/completion | server-confirmed only | SRC: server-backed collection/badge queries; do not compute from local Tried. Figma 2/4 and 6/6 are samples and must remain explicitly illustrative until data fixture/contract verified. |
| C-05 | Collection award/badge | show only earned server response | SRC: `earned` filter in Passport; award rule itself remains backend contract. Figma complete screen is illustrative. |
| U-01 | Updates destination/list | Activity notifications | SRC route; event semantics and all row actions still OPEN. |
| U-02 | Updates empty/unread/read/count/retry | show API response; mark read where supported | SRC endpoint family noted in prior audit; detailed interaction audit OPEN. |
| R-01 | Category list/item | Category → Beer | SRC routes; row-level source/back audit OPEN. |
| R-02 | Brewery list/detail/beer row | Brewery → Beer | SRC routes; row-level state audit OPEN. |
| R-03 | Friends list / add/remove/request | friend state from server response; 202 means pending request when applicable | SRC route/API inventory. Client presentation of pending response OPEN. |
| R-04 | Search Users/query/result | search profile; result → Friend Profile | SRC routes. Query privacy and result errors OPEN. |
| R-05 | Friend Profile/private profile | profile visibility and request state | SRC: private requests may be pending (202); don't display confirmed friend from pending. OPEN integration behavior. |
| R-06 | Profile edit / Account / sign out | save account data / auth transition | SRC routes; per-control contract/Present audit OPEN. |
| A-01 | Login / Create Account / Complete Profile | submit, validate, provision, navigate | SRC route inventory; validation/provider controls OPEN. |
| A-02 | Update Required gate | policy-specific update/exit action | Figma/inventory lead; exact platform behavior not confirmed in this pass. |
| X-01 | Native share / OS/back / deep link entry | platform overlay and validated route intake | Native Share is SRC; back stack tested only on badge screen; deep-link route handled by app pipeline, prototype entry OPEN. |

**Coverage note:** This is an initial row-level matrix across the handoff inventory, not a claim that every action has been click-tested. App route coverage is source-backed where marked SRC; remaining rows explicitly say OPEN/REQ. Full counts by each hidden/child control require the remaining screen-by-screen editor audit.

### Heritage layout and token register — current evidence vs specification

The actual existing copied pilot frames observed in the editor are 390 × 844, vertical prototypes with Clip content enabled. Home is 390 × 1125, so it is taller and scroll-dependent. These are design px in Figma, not verified runtime points. The prototype’s fixed navigation, safe-area inset, scroll container, 44 pt hit areas, narrow-width wrapping, and dynamic type have not been inspected or verified. Existing static concept frames are not proof of reusable Auto Layout.

Use the app-pinned semantic role values below as the styling target; values are source verified in `theme/palette.ts`, but assignment to this Figma pilot is **proposed** except the cream root fills listed above.

| Role | Day | Night | Intended use |
|---|---|---|---|
| Canvas | `#FAF7F1` | `#081723` | screen |
| Surface | `#FFFCF5` | `#142F44` | cards/sheets |
| Header/action/ink | `#142F44` | `#142F44` | structure/primary action |
| Body text | `#1C2732` | `#FAF7F1` | primary text |
| Secondary text | `#586572` | `#C0C7C8` | metadata |
| Earned ornament | `#D5B06B` | `#EECC70` | confirmed earned state only |
| Error | `#A6313B` | `#FF9C9C` | error |
| Success | `#28634C` | `#82C6A2` | confirmed success |
| Boundary | `#93846C` | `#65717A` | relevant edges |
| Banner | `#081723` | `#142F44` | hero/banner |
| Gold line | `#9E6E18` | `#D5B06B` | decorative line |
| Beer amber | `#F1A104` | `#F1A104` | illustration only |

Typography source says Fraunces for display and platform sans for body, but no bundled Fraunces file was confirmed. Figma text style creation, dark mode, component variants, contrast audit, 44×44 hit-target verification, 320/360-width variants, and large text remain pending Frank’s design review and follow-up edit.

### Asset/spec register with inspected app-side intrinsic data

| ID / asset | Source and repository copy | Intrinsic data inspected | Intended placement / crop / fallback |
|---|---|---|---|
| ART-01 Lighthouse Coast Day | [Drive source](https://drive.google.com/file/d/1npXqwP3TXeSzDWsh45_MzY9ilCAgbBT_/view); `beer-passport/assets/beer-detail/lighthouse-coast-day.png` | 2187 × 528 px, RGB, no alpha, 4.142:1 (read-only `file` inspection of release checkout) | Existing BeerScreen hero uses resizeMode contain; art spans its hero slot, preserve source ratio and right-side lighthouse focal. |
| ART-02 Standard Pint | [Drive source](https://drive.google.com/file/d/1UDlWLItY7KUmobiteljsIgho2TBwAgpv/view); `beer-passport/assets/beer-detail/standard-pint.png` | 1920 × 1280 px, RGB, no alpha, 1.5:1. It is an opaque RGB export, not a transparent cutout. | Existing BeerScreen layers pint above banner with contain; source asset includes its own background, so check seam against banner before enlarging. Fallback is app detail unavailable-art treatment/neutral placeholder; exact exported artwork bounds not measured. |
| ART-03 Lighthouse Coast Night | [Drive source](https://drive.google.com/file/d/1TqQX1Q9WIq5k2cFpDyv4taBWBMdUjj3c/view) | Drive metadata does not expose dimensions; app-side Night copy was not found in `assets/beer-detail` | Later Night hero proposal only; verify exported pixels and rights before implementation. |
| ART-04 Heritage concept board | [Drive source](https://drive.google.com/file/d/1qjnkMmxPpum8CWexDf-zTSdJK9UWgc6t/view) | Reference only; intrinsic metadata not inspected here | Visual direction only; don't use flattened frame as UI asset. |
| ART-05 nav icons | [UI icon Drive folder](https://drive.google.com/drive/folders/11LwSYYpxmobZfB9UVU5FDoYhRvJUP4sm) | Individual icon source file dimensions/revisions not inspected | Candidate 24 px art within ≥44 pt hit areas; app uses icon library today. Select an exact source/placement in future editable library. |
| ART-06 Passport covers/stamps | [Passport art folder](https://drive.google.com/drive/folders/16-H3_E8ut0S2Y1KoMqr0YOsF6m1Vy5gt) | Intrinsic dimensions, alpha, exact revision and rights not yet inspected | Keep as later optional decorative art; use stamps only after server-confirmed Tried/award. |

Drive owner-supplied files were visually opened in Chrome in the prior audit, but Drive access does not establish redistribution rights. The current Figma edits do not place these images; license basis, Drive revision history, rendered bounds and device-crop review remain open.

### Click-through QA and next gate

- **PASS (Present observation):** Original main grayscale Home → Discover → Orchard result → Beer detail → Mark tried → Saving → Saved → Passport was previously walked. All sample beer data/session success are simulation.
- **PASS (Present observation):** On the repaired copy, See your badges opened Your Badges; Back returned Home.
- **PASS (editor inspection):** copied root frames report 390 × 844 and `#FAF7F1`; Home remains 390 × 1125.
- **NOT RUN:** a full Present pass on every repaired-copy edge; success/failure retry routes; Like/Unlike/un-try/Share because those controls are absent from the grayscale detail; source return from Search/Browse/Passport/Collection; tab persistence; narrow viewport and large text; simulator comparison; collection row View and See all.
- **BLOCKED BY SCOPE/DECISION:** The request requires pilot review by Frank before remaining journeys are styled. Current interactive page only has canvas fills and still starts at sign-in. No approval for product changes, ambiguous save reconciliation, Night token approval, or art licensing is recorded here.
- **Next review requested:** Please review the repaired-copy routes/labels and the interactive page’s partial cream treatment; decide whether the combined “My collections & badges” entry should remain a single destination; approve/revise the day token treatment and resolve whether the save-timeout/check-Passport path is a design-only simulation or should map to an existing recovery response. After review, finish inner component styles and art placement, then apply approved patterns in roadmap order. No app source was changed and no PR was merged.


### Figma pilot edit correction — final editor inspection

On the interactive page, the selected `02 Discover` frame’s `Screen body` group uses Auto Layout vertical, width 390, height 702, 24 px horizontal padding, 16 px vertical padding, 16 px gap, Clip content on. Its existing four grayscale selection colors were remapped in place: `#1F1F1F → #1C2732` (primary ink), `#FFFFFF → #FFFCF5` (surface), `#404040 → #142F44` (navy structure/action), and `#999999 → #586572` (secondary text). The selected body group’s color summary confirmed those four values. Other frames only have the cream root fill recorded above; do not generalize this four-color treatment to them yet.

**Theme documentation discrepancy:** `theme/palette.ts` at the pinned SHA labels `heritageDay*` and `heritageNight*` as the approved semantic palette synced to the December concept/artwork. The same SHA’s `AGENTS.md` says current dark values are structural placeholders and explicitly not approved. Follow the palette values as code evidence, but treat whether those Night values are design-approved for this Figma pilot as an open CTO decision; no dark style was applied.


## Figma execution update — 2026-12-10

The Figma working copies were edited in Chrome and reopened in fresh Present tabs. Original pages remain intact.

### Saved starts and review paths

- [Grayscale Home start — Present](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-437&page-id=302%3A356&starting-point-node-id=302%3A437&show-proto-sidebar=1) opens Home in fresh Chrome. Present confirms Home → Discover using “Discover a beer”. A prior Home → Your Badges → Home walk is recorded above.
- [Heritage Day Home start — Present](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-1818&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1) opens Home in fresh Chrome. A stale 302:1738 link opened sign-in; the verified Home link uses 302:1818.
- [Grayscale sign-in review](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-357&page-id=302%3A356&starting-point-node-id=302%3A357&show-proto-sidebar=1) and [Passport collections showcase](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-935&page-id=302%3A356&starting-point-node-id=302%3A935&show-proto-sidebar=1) remain separate named flows in the Present flow menu: “Sign in · grayscale review” and “Passport · collections showcase”. The Heritage page flow menu also has “Sign in · grayscale review”, “Passport · collections showcase”, and “Home · Main journey”.
- [Editable Heritage Day Home](https://www.figma.com/design/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-1818&page-id=302%3A1737) is 390 × 1125 px and vertically scrolls. Its Day canvas/card palette is visible in Present. [Editable Discover frame](https://www.figma.com/design/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-1947&page-id=302%3A1737) is node 302:1947, 390 × 844 px, with vertical content and clipped frame. [Editable Passport](https://www.figma.com/design/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-2316&page-id=302%3A1737) distinguishes “My collections” from “My badges” under “My Passport” in the editor. The combined destination remains a separate review/proposal from the two Passport sections.

### Present observations and outcomes

| Check | Result | Evidence |
|---|---|---|
| Fresh grayscale Present entry | PASS: Home is visible at the saved Home start | [Present link](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-437&page-id=302%3A356&starting-point-node-id=302%3A437&show-proto-sidebar=1) |
| Grayscale Home → Discover | PASS: Discover screen opens | same Present link |
| Discover query and browse | PARTIAL: “Orchard” query text explicitly is static and text entry is not simulated | Discover frame in Present |
| Grayscale Discover result → beer detail | PASS on fresh Present re-run: Home → Discover node 302:566 → “View beer” → detail node 302:622. This supersedes the earlier inconclusive black-canvas walk. | [Grayscale Home start](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-437&page-id=302%3A356&starting-point-node-id=302%3A437&show-proto-sidebar=1) |
| Heritage pilot Discover result → beer detail | PASS: Present navigated from the pilot Home through Discover to Beer Detail node 302:2003 after “View beer”; editor Prototype panel independently showed On click → Navigate to → 03 Beer Detail · Not tried | [Pilot Discover frame](https://www.figma.com/design/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-1947&page-id=302%3A1737) and [detail in Present](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-2003&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1) |
| Fresh Heritage Home entry | PASS: 302:1818 shows the Heritage Home, with cream canvas and navy feature card | [Present link](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-1818&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1) |
| Pilot beer detail art | PASS for current composition in fresh Present: real Day banner and Standard Pint render, title/brewery/facts/copy/Mark tried remain readable, and the opaque pint backing is deliberately outlined. Missing-art fallback is hidden only in normal detail and remains in its separate variant. Home still shows its line-art placeholder. |
| Like/Unlike, remove Tried, Share, mutation retry, save failure/success, Passport return | NOT VERIFIED in Present; no claim of repair. |
| Discover catalog and Passport personal collection return routes | NOT VERIFIED in Present; the source contract and distinct frame labels remain in the 52-row matrix. |
| Four tab destinations, all Home hotspots, narrow layout, large text | NOT RUN in this pass. |
| Simulator / live backend | NOT RUN; source inspection is recorded separately and sample progress/awards are illustrative only. |

### Day art placement specification and current Figma render

The release source at the pinned SHA uses the full-width Day lighthouse in a 250 px-tall Beer Detail hero with resizeMode contain, then layers the pint above it. On a 390 px-wide frame, the Day banner’s 2187 × 528 source ratio yields a 390 × 94.2 px fitted image, centered within the 390 × 250 px hero. Standard Pint is an opaque 1920 × 1280 RGB source in a 148 × 164 px contain box; at native ratio its fitted image is 148 × 98.7 px, centered in its box. Source layout puts this box above the banner, bottom-anchored with a -14 px bottom margin. The Standard Pint’s opaque backing makes the contact edge a seam risk; use a deliberate cream mask/card that matches the image backing and overlaps the banner, rather than implying transparency. Keep the existing unavailable-art placeholder for the missing-art variant. These are app-source geometry and recommended placement specs, not observed Figma render bounds.

Drive provenance: [Lighthouse Coast Day PNG](https://drive.google.com/file/d/1npXqwP3TXeSzDWsh45_MzY9ilCAgbBT_/view), 2187 × 528 px, RGB/no alpha; [Standard Pint PNG](https://drive.google.com/file/d/1UDlWLItY7KUmobiteljsIgho2TBwAgpv/view), 1920 × 1280 px, RGB/no alpha. Exact Figma crop/anchor/render bounds, final mask, Night treatment, asset rights, and 320/360-width or large-text clipping remain open.

This update supersedes the initial “no Figma node changed” statement for subsequent work: Home flow starts, flow names, the copied Passport heading/section labels, and Day palette fills were edited. It does not mean the grayscale journey or color pilot is fully repaired. No app code changed; mobile PRs, if separately authorized, target app release/2.0. This documentation remains in hub PR #36, based on hub main; it has not been merged.


### Figma Day artwork execution — fresh Present observation

The real Lighthouse Coast Day and Standard Pint files were inserted into editable frame `03 Beer Detail · Not tried` (node `302:2003`) on the interactive pilot page. The normal detail's `Original missing-art fallback` group is hidden; the missing-art frame and retained layer are still available as review variants.

- **Banner:** Drive source [Lighthouse Coast Day PNG](https://drive.google.com/file/d/1npXqwP3TXeSzDWsh45_MzY9ilCAgbBT_/view), app source `beer-passport/assets/beer-detail/lighthouse-coast-day.png`, intrinsic 2187 × 528 px RGB/no alpha (4.142:1). Figma rendered as contain at X=0, Y=84, W=343.79, H=83 design px in the 390 × 844 frame on the latest editor selection; right-side lighthouse is preserved, with 46.21 px of unused frame width. No crop. This is below the app source's full-width 390 × 94.2 fitted target.
- **Pint:** Drive source [Standard Pint PNG](https://drive.google.com/file/d/1UDlWLItY7KUmobiteljsIgho2TBwAgpv/view), app source `beer-passport/assets/beer-detail/standard-pint.png`, intrinsic 1920 × 1280 px RGB/no alpha (1.5:1). Current image layer bounds are X=218, Y=84, W=148, H=99 design px; contain/no crop. It is right-aligned with 24 px right inset (source app intent is centered), and has an inside 1 px `#93846C` stroke as a deliberate outline around its opaque cream backing.
- **Layer and seam inspection:** the pint overlaps the banner on the right; its opaque cream backing remains visibly distinct at the boundary, and its frame demarcates the backing. Current fresh Present shows the title and brewery text obscured and only the ABV/fact line visible above body copy. Thus seam treatment is visible but composition is **FAIL** for readable beer identity. The frame must be restructured so the art sits in a dedicated hero region before the title rows, and title/brand remain exposed at narrow and normal widths. Do not report the color pilot as complete.
- **Fallback:** the missing-art card is hidden in the normal frame only; use the existing `03 Beer Detail · Load error` / unavailable-art variant when art is missing. Home still contains its lighthouse line-art placeholder.
- **Fresh Present path:** new Chrome tab opened the verified Heritage Home start, then clicked “Discover a beer” to node `302:1947`, then “View beer” to `302:2003`. This is **PASS** for the pilot route and **FAIL** for the detail art composition in that exact saved render. Grayscale Present was not re-run in this continuation.
- **Viewport and type:** narrow frame and large-text clipping were not evaluated in this Present run. No simulator/backend run was performed. Source inspection at pinned app SHA remains a separate evidence class; prototype values remain illustrative and must not stand in for server-confirmed progress/awards.

This execution update supersedes prior claims that artwork was unplaced or the Figma image chooser was blocked. It records the actual partial placement and its current visible failure. No mobile code was changed.


## Latest saved-state audit — 2026-12-10

This section supersedes the earlier unplaced-art and detail-composition-failure observations above. It records new Chrome Present walks after the saved Figma edits. The release-source and simulator evidence classes remain separate.

### Day detail and source return

In a fresh Present tab, Home `302:1818` → Discover `302:1947` via “Discover a beer” → Beer Detail `302:2003` via “View beer” **PASS**. The saved Day render shows Orchard Amber, Example Brewery, beer style/ABV, description, illustrative-data note, Mark tried, and helper copy without overlap. Detail Back returns to the same Discover screen **PASS**. The search query is still static text (“Orchard”); typed entry is not simulated.

Measured in Figma Design at the 390 × 844 frame:

| Layer | X / Y | W / H | Crop / anchor / order | Source and fallback |
|---|---:|---:|---|---|
| Banner - Lighthouse Coast - Day (Navy on Cream) | 0 / 84 px | 390 / 94 px | Contain; no crop; left edge spans full frame, lighthouse focal remains on right; banner behind pint | [Drive Day PNG](https://drive.google.com/file/d/1npXqwP3TXeSzDWsh45_MzY9ilCAgbBT_/view), app copy `assets/beer-detail/lighthouse-coast-day.png`, intrinsic 2187 × 528 RGB/no alpha. If unavailable, the normal detail does not show this layer; use the separate missing-art treatment. |
| Glassware - Standard Pint | 218 / 84 px | 148 / 99 px | Contain; no crop; right anchored with 24 px right inset; pint above banner; inside 1 px `#93846C` stroke around opaque backing | [Drive Standard Pint PNG](https://drive.google.com/file/d/1UDlWLItY7KUmobiteljsIgho2TBwAgpv/view), app copy `assets/beer-detail/standard-pint.png`, intrinsic 1920 × 1280 RGB/no alpha. Keep the existing unavailable-art fallback on the separate variant. |

The measured banner is the 390 × 94 px contain fit expected from its 4.142:1 source ratio. Pint artwork is 148 × 99 px and has a visibly opaque cream rectangle; the stroke frames its boundary where it overlaps the banner. Source app layout centers the pint image box; this Figma pilot places it right with a 24 px inset to preserve the left-aligned copy. That anchor is a design choice for review, not a source-code match. The crop is zero on both layers. Detail text positions in the editable Screen body: title Y=190, brewery Y=232, style/ABV Y=250, description Y=280, illustrative note Y=340, Mark tried Y=400, helper text Y=460 (design px). Home art remains a placeholder.

### Grayscale journey re-run

Fresh Chrome Present opened the grayscale Home start and confirmed:

| Check | Outcome | Evidence |
|---|---|---|
| Home → Discover | PASS | [Grayscale Home start](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-437&page-id=302%3A356&starting-point-node-id=302%3A437&show-proto-sidebar=1) |
| Discover “View beer” → Beer Detail | PASS: node 302:566 → 302:622; the earlier black-canvas/not-confirmed result is superseded | same Present link |
| Beer Detail → Mark tried → Saving | PASS: clicked Mark tried and reached Saving node 302:656 | [Saving frame in Present](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-656&page-id=302%3A356&starting-point-node-id=302%3A437&show-proto-sidebar=1) |
| Saving → Tried saved | PASS: Present auto-advanced to node 302:672 after its brief pause | [Saved frame in Present](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-672&page-id=302%3A356&starting-point-node-id=302%3A437&show-proto-sidebar=1) |
| Tried saved → View Passport | PASS: reached Passport node 302:739 | [Passport frame in Present](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-739&page-id=302%3A356&starting-point-node-id=302%3A437&show-proto-sidebar=1) |
| Tried saved → Back to Discover | Visible control at confirmation; **not clicked in this walk** | Same saved frame |
| Passport “View collections & badges” → collection showcase | PASS: reached node 302:935; this is a combined showcase proposal with separate My collections/My badges sections and sample statuses | [Collection showcase](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-935&page-id=302%3A356&starting-point-node-id=302%3A437&show-proto-sidebar=1) |
| Passport collection “View” → collection detail | PASS: reached node 302:969; sample progress reads 2 of 4 / 50% and explicitly states it is illustrative | [Collection detail](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-969&page-id=302%3A356&starting-point-node-id=302%3A437&show-proto-sidebar=1) |
| Collection detail Back → source collection view | FAIL / not confirmed: clicking the visible “‹ PASSPORT” label did not navigate in Present | same detail link |

The save flow explicitly says it automatically confirms after a pause and that no live service is connected. This is a **prototype simulation**, not release behavior; the proposed timeout / “Check Passport” path remains separate and unverified. Likewise, visible “2 of 4”, 50%, and earned/not-yet examples do not assert server awards. The source contract evidence for progress/awards stays authoritative and no simulator/backend was used.

### Day pilot Discover catalog entry

Fresh Day Present: Discover `302:1947` → Browse → Collections catalog `302:1924` → first “View collection” → detail `302:2350` **PASS for entry**. The shared detail header is labeled “‹ Passport” and did not navigate when clicked; it cannot yet satisfy the required source-aware return for Discover catalog vs Passport personal collections. The same destination therefore remains a combined-route proposal until separate return destinations are wired and tested. The grayscale collection entry is likewise only a combined showcase proposal, not proof of separate server-backed personal/catalog behavior.

### Not verified in this continuation

Like/Unlike, removal from Tried, native Share overlay, beer-read retry, Tried/Liked-read retry, save failure/retry, source-preserving continuation from success, Passport collection catalog/personal view separation, Home hotspots beyond Discover/Your Badges, all four tabs, narrow layout, large type, and collection-detail return remain not verified. No simulator or backend was run. Source code at the pinned SHA verifies implemented contracts only; it does not prove Present or service behavior. The 52-row matrix retains source-backed vs observed vs planned/unverified labels.


## Collection return verification update — 2026-12-10

**Editor observation:** On `03 · Heritage interactive pilot`, the `‹ PASSPORT` text control on `16 Collection Detail · In progress` previously had no prototype interaction. A click navigation was added to `04 Passport · Tried`. This is a direct return to the Passport frame and is not source-aware for both catalog and personal collection entry points.

**Fresh Present observation:** Opened the pilot detail in the Home · Main journey Present, tapped `‹ PASSPORT`, and Present reached node `302:2120`, showing Passport / Beers you’ve tried. **PASS for returning to Passport.** This does not verify a separate Passport personal-collection detail route. The target is still the grayscale-style Passport frame (gray background and “Illustrative example · session only”), and the collection detail header still says `GRAYSCALE FLOW`; therefore this return-link repair does not complete the Heritage Day Passport styling or source-aware collection split.

| Check | Result | Evidence |
| --- | --- | --- |
| Collection detail `‹ PASSPORT` interaction exists | PASS in editor; click → Navigate to `04 Passport · Tried` | [Editable collection detail](https://www.figma.com/design/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-2356&page-id=302%3A1737) |
| Detail → Passport return | PASS in saved Present; landed at `302:2120` | [Pilot collection detail Present](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-2350&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1) |
| Day Passport visual treatment | FAIL / outstanding: return target visibly remains grayscale-style; no Night/Day style parity inferred | [Passport editable frame](https://www.figma.com/design/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-2316&page-id=302%3A1737) |
| Catalog vs personal collection detail | PARTIAL: both currently converge on shared detail; catalog source-aware return and distinct personal route remain outstanding | [All Collections catalog](https://www.figma.com/design/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-1924&page-id=302%3A1737) |

No simulator or server was used; collection counts, earned awards, completion status, and recoveries remain illustrative in the prototype. Earlier unverified rows remain unverified unless this section names a passing check.


### Pilot label correction
The collection-detail status label was changed in Figma from `GRAYSCALE FLOW` to `HERITAGE DAY` and reopened in Present at node `302:2350`; the new label is visible. This is a copy label only: the collection frame’s layout/colors and Passport destination remain grayscale-style, so do not treat it as Day visual completion. Updated editable frame: [Collection detail](https://www.figma.com/design/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-2350&page-id=302%3A1737).


## Day journey and collection loop verification — 2026-12-10

This update records saved Figma edits and fresh Chrome Present sessions. It supersedes earlier “not verified” rows only where listed below. It does not claim mobile service execution or that the whole detail/recovery control set is complete.

### Saved prototype edits

- In the `07 Tried · Saved` confirmation, “Back to Discover” now navigates to `02 Discover`, and “View Passport” now navigates to the Day `15 Your Badges` frame (node `302:2316`). These are explicit prototype destinations. The same shared confirmation has one Discover return target; other source contexts still need source-specific instances/targets if used from Passport, Home, or browse.
- Both collection routes now use distinct instances of the same collection-detail design. The Discover catalog button opens `18 Collection Detail · Catalog` (node `339:328`), whose `‹ DISCOVER` control returns to `18 All Collections` (node `302:1924`). Passport “My collections → View” opens the personal detail (node `302:2350`), whose `‹ PASSPORT` control returns to the Day personal Passport (node `302:2316`). My collections and My badges remain separate sections.
- The Passport target shows “HERITAGE DAY”, distinct “My collections” and “My badges”, sample “2 of 4” collection progress and an earned sample badge. The collection-detail label and personal/catalog return controls are visible. These sample values are illustrative; no server or simulator was called.

### Fresh Present results

| Check | Result | Present evidence |
|---|---|---|
| Discover catalog → catalog detail | PASS: fresh tab started at catalog `302:1924`; “View collection” opened `339:328`; header visibly says `‹ DISCOVER`. | [Catalog start](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-1924&page-id=302%3A1737&starting-point-node-id=302%3A1924&show-proto-sidebar=1) · [Catalog detail](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=339-328&page-id=302%3A1737&starting-point-node-id=302%3A1924&show-proto-sidebar=1) |
| Catalog detail → catalog | PASS: `‹ DISCOVER` returned to `302:1924`. | [Catalog return](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-1924&page-id=302%3A1737&starting-point-node-id=302%3A1924&show-proto-sidebar=1) |
| Passport personal collection → detail → Passport | PASS: Day Passport `302:2316` → “View” → `302:2350` → `‹ PASSPORT` → `302:2316`. | [Day Passport start](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-2316&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1) · [Personal detail](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-2350&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1) |
| Home → Discover → beer detail | PASS in fresh tab: Home `302:1818` → Discover `302:1947` → detail `302:2003`. | [Day Home start](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-1818&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1) |
| Mark tried → simulated saving → confirmation | PASS in fresh Present: Mark tried opens the Saving frame; the prototype timer auto-advances to `07 Tried · Saved`. “No live service is connected” is visible in the saving frame. | [Day save start](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-2003&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1) · [Saved state](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-2053&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1) |
| Saved confirmation → Day Passport | PASS: clicked “View Passport”; Present reached `302:2316` and showed the Day personal collections/badges view. | [Day Passport](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-2316&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1) |
| Saved confirmation → Discover | PASS: editor destination was changed to `02 Discover`. Present control is labelled “Back to Discover”. (The cross-entry route beyond the Discover source was not re-tested.) | [Editable saved confirmation](https://www.figma.com/design/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-2053&page-id=302%3A1737) |
| Recovery, Like/Unlike, removal from Tried, Share, beer-read/Tried-read retries | NOT RUN / not complete in this pass. No passing claim. | See the frame/control gaps below. |
| Narrow screen and large-text example | NOT RUN in this pass. | No responsive/text scaling claim. |
| Grayscale full journey | NOT re-run in this continuation. | Earlier grayscale evidence remains separate and unchanged. |
| Simulator/backend | NOT RUN. | Present simulation and sample progress are not server evidence. |

### Pilot asset register update

| Asset | Exact saved placement in Day detail `302:2003` | Source, crop, stacking, fallback |
|---|---|---|
| Lighthouse Coast Day banner | 390 × 94 design px at X=0, Y=84 in the 390 × 844 frame. | [Drive Day PNG](https://drive.google.com/file/d/1npXqwP3TXeSzDWsh45_MzY9ilCAgbBT_/view), source 2187 × 528 px RGB/no alpha; contain, zero crop, full-width with lighthouse focal on right; banner behind pint. Use the separate missing-art variant if art is unavailable. |
| Standard Pint foreground | 148 × 99 design px at X=218, Y=84; right anchor leaves 24 px inset. | [Drive Standard Pint PNG](https://drive.google.com/file/d/1UDlWLItY7KUmobiteljsIgho2TBwAgpv/view), source 1920 × 1280 px RGB/no alpha; contain, zero crop, above banner, inside 1 px `#93846C` boundary frames opaque cream backing. The fallback remains separate and is not overlaid on the normal detail path. |

### Remaining gaps by frame and control

- `03 Beer Detail · Not tried (302:2003)` — only “Mark tried” is currently exposed in this Day path. Like, Unlike, removal from Tried, Share overlay, beer-read retry and Tried/Liked-read retry are still absent or not verified in the color pilot. Detail Back was previously verified to Discover, but return paths from Passport and collection detail are not exercised here.
- `06 Tried · Saving` / `07 Tried · Saved` — the saved states still have grayscale surfaces. The auto-confirm simulation must remain visibly identified; this is not the app’s server mutation result. The confirmation’s current explicit Back target is Discover and should be duplicated or otherwise made source-aware for any other origin.
- `03 Beer Detail · Load error` and recovery variants — Retry, failure and original-source return paths were not run in this pass.
- `01 Home (302:1818)` — hero still has “LIGHTHOUSE - COAST line-art placeholder”; hero does not yet use the actual Day artwork.
- All pilot frames — narrow viewport and large text remain unchecked; four tabs, Home hotspots outside the tested Discover CTA, Share, state-control coverage and grayscale matching remain open.
- `18 Collection Detail · Catalog (339:328)` shares the design and has a fixed Discover return target. `16 Collection Detail · In progress (302:2350)` is a separate personal instance with a fixed Passport return target. This intentionally preserves origin per instance; exact Present loop evidence is above.

This update records actual saved Figma edits and Present observations. The native app remains untouched. Source inspection, Present observations, and simulator/backend checks are separate evidence classes; no award/progress values in this prototype are server-confirmed.

### Latest continuation — detail controls and recovery (2026-12-10)

This pass reopened the two working copies in fresh Chrome Present tabs and distinguished saved editor wiring from clicks in Present.

| Check | Result and evidence |
|---|---|
| Day Home start | PASS: fresh Present opened 01 Home (302:1818). Home still visibly contains the LIGHTHOUSE - COAST line-art placeholder; replacement with selected Day artwork is not done. [Day Home Present](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-1818&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1) |
| Day Home → Discover | PASS: clicked Discover a beer; Present reached 02 Discover (302:1947). |
| Day Search result → beer detail | PASS: clicked View beer; Present reached 03 Beer Detail · Not tried (302:2003). Scroll exposes Mark tried and Like. At initial scroll position, the action area is below the fold; it is reachable by scrolling. |
| Like destination | EDITOR WIRED; PRESENT CLICKED; VISUAL PARITY FAIL. Duplicated Like control node 346:338, label Like, X=24/Y=468, 342×52. Click destination set in Prototype inspector to 03 Beer Detail · Tried; Present reached 302:2282, showing B/P Beer artwork unavailable placeholder and grayscale styling rather than Heritage Day. Do not count Like/Unlike complete. [Like control in editor](https://www.figma.com/design/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=346-338&page-id=302%3A1737) · [Observed Present target](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-2282&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1) |
| Grayscale Home → Discover | PASS in fresh Present: Home 302:437 opened; Discover CTA click reached 302:566. [Grayscale Home Present](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-437&page-id=302%3A356&starting-point-node-id=302%3A437&show-proto-sidebar=1) |
| Day recovery and save | Prior Present evidence remains: Mark tried → simulated Saving → Saved → View Passport reached Day Passport. This continuation did not re-run those clicks. Day card edits on Saving (302:2037) and Saved (302:2061) are editor-saved with #FFFCF5 surfaces and #93846C inside strokes; Present rendering of these edits is not rechecked. |
| Read retries, save failure, status failure, Unlike, remove Tried, Share | NOT COMPLETE / no passing Present evidence. The beer-load retry surface exists at 03 Beer Detail · Load error; separate Tried/Liked-status read failure and save-mutation failure states with shipped behavior are not verified. No verified Unlike state, Tried record deletion return state, or native Share overlay in Day. |
| Back from Search, Browse, Passport, collection detail; saved return per origin | NOT RUN in this continuation. Previously recorded Discover/catalog and Passport/personal collection loops remain as specified above; these do not establish all beer detail and saved-confirmation source returns. |
| Narrow frame / large text | NOT RUN. |
| Simulator/backend | NOT RUN. Present progress, Like, Tried, and save are illustrative only; no server or award claim. |

### Current control/state gaps by node

- 01 Home (302:1818): replace Lighthouse Coast placeholder with source artwork; preserve fallback only in missing-art variant.
- 03 Beer Detail · Not tried (302:2003): Like 346:338 is a duplicated visual control, currently reaches grayscale 302:2282. It needs a Day-styled liked/record-present state and an explicit Unlike/delete-record transition. Add and Present-verify Share overlay and separate Tried/Liked status-read failure/retry.
- 03 Beer Detail · Tried (302:2282): current target displays B/P placeholder artwork and grayscale styling. It does not meet Day detail parity. Add a distinct Unlike affordance/state and a remove-Tried action that remains on detail while representing deleted record.
- 03 Beer Detail · Load error: beer-read failure has separate copy and Retry affordance in the existing frame; click behavior and recovery return to source need fresh Present verification.
- 06 Tried · Saving (302:2037) and 07 Tried · Saved (302:2061): Day card colors/strokes were editor-saved, but not rechecked in Present this continuation. Saving remains labeled simulation, not the release server response. Release save failure has no dedicated retry action; proposed retry or timeout/Check Passport flow must remain labeled proposal.
- All return origins and all recovery controls: exact source-preserving targets and click evidence still needed; present states alone do not verify behavior.
- Responsive review: no narrow viewport or large-text run in this continuation.

Source behavior remains pinned to release/2.0 SHA 349950abbbe7ccb77fd79a4f4f5212cdbd83717f and mobile PR #71. The release implementation allows Like to create a user-beer record, clears only the liked flag on Unlike, deletes the user-beer record when Tried is removed, refetches beer/status read queries on distinct Retry controls, uses native Share, and reports save mutation errors without a dedicated retry control. Present observations above are prototype behavior only; simulator/backend evidence is absent.

## Heritage Day continuation — controls, recovery and source returns (2026-12-10)

This continuation supersedes earlier “not complete / not verified” entries only for the rows explicitly listed here. It records saved Figma edits and clicks in Chrome Present. App-source evidence remains the existing inspection pinned to `release/2.0` SHA `349950abbbe7ccb77fd79a4f4f5212cdbd83717f`; no mobile code was changed. No simulator or backend was run.

### Saved Day edits and frame references

- Replaced the Day Home lighthouse placeholder with the owner-supplied Lighthouse Coast Day image. The slot is 302 × 72 design px, FIT, no crop. See the [Day Home Present](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-1818&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1) and [editable Home frame](https://www.figma.com/design/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-1818&page-id=302%3A1737).
- The normal beer-detail hero keeps the Lighthouse Coast Day background at X=0/Y=84, 390 × 94 design px, FIT/no crop; Standard Pint foreground at X=218/Y=84, 148 × 99, contain/no crop, above the banner. The pint is opaque RGB; its cream backing is framed by a deliberate 1 px `#93846C` boundary. Day artwork sources: [Lighthouse Coast Day PNG](https://drive.google.com/file/d/1npXqwP3TXeSzDWsh45_MzY9ilCAgbBT_/view), source 2187 × 528 px RGB/no alpha; [Standard Pint PNG](https://drive.google.com/file/d/1UDlWLItY7KUmobiteljsIgho2TBwAgpv/view), source 1920 × 1280 px RGB/no alpha. The missing-art illustration remains a separate fallback variant. The [Day detail Present](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-2003&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1) visibly contains both images.
- Saving (302:2037), Saved (302:2053), and Save failure (411:383) use the Heritage Day surface treatment. Saving no longer auto-advances. It explicitly labels the outcome simulated and offers separate Continue-to-simulated-confirmation and Preview-release-save-failure controls. Saved copy states the prototype-session outcome and makes no live-service, collection-progress, or badge claim.
- Day state frames: [Liked](https://www.figma.com/design/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=411-420&page-id=302%3A1737), [Tried / remove control](https://www.figma.com/design/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=411-455&page-id=302%3A1737), [Tried record removed](https://www.figma.com/design/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=411-489&page-id=302%3A1737), [Tried-status read failure](https://www.figma.com/design/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=411-527&page-id=302%3A1737), [Liked-status read failure](https://www.figma.com/design/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=411-563&page-id=302%3A1737), [Share overlay](https://www.figma.com/design/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=411-374&page-id=302%3A1737), and [save failure](https://www.figma.com/design/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=411-383&page-id=302%3A1737). These are prototype illustrations; they do not write user-beer records.

### Evidence by type

**Editor wiring (structural read of saved prototype connections)**

| Origin / surface | Detail frame → Back target | Save confirmation → return target |
|---|---|---|
| Discover search | 302:2003 → 302:1947 Discover | Main Saved 302:2053 → Discover 302:1947 |
| Discover Browse | 417:360 → 417:330 Browse | 417:465 → 417:330 Browse |
| Passport Tried | 417:550 → 302:2120 Passport | 417:655 → 302:2120 Passport |
| Passport My collections | 417:735 → 302:2350 personal collection detail | 417:840 → 302:2350 personal collection detail |
| Discover collection catalog | 417:902 → 339:328 catalog collection detail | 417:1007 → 339:328 catalog collection detail |

Catalog collection detail (339:328) and personal collection detail (302:2350) are separate instances with their own return targets. Discover’s catalog entry stays distinct from Passport’s personal “My collections”; My badges remains a separate Passport section. The established loops remain Discover catalog 302:1924 → 339:328 → 302:1924 and Passport 302:2316 → 302:2350 → 302:2316. Sample progress such as 2 of 4 / 50% is explicitly illustrative.

**Present observations (click-tested in Chrome)**

| Check | Result |
|---|---|
| Home artwork | PASS: fresh Present shows Lighthouse Coast Day in the Home hero slot, replacing the line-art placeholder. |
| Like / Unlike | PASS: Like from the Day removed-record detail reaches Day Liked 411:420; its visible Unlike returns to the normal Day detail 302:2003. Labels describe sample state only. |
| Remove Tried | PASS: clicked Remove Tried from 411:455; Present reaches 411:489, remains on Day detail, and shows “Tried record removed · detail stays open”. |
| Share | PASS: main Day Share opens overlay 411:374; Done closes it. It is labelled as a visual native-share approximation, not an OS share-sheet execution. |
| Beer-read failure | PASS: 302:2020 shows a separate beer-load error; Retry returns to Day detail 302:2003. |
| Tried-status read failure | PASS: 411:527 has separate failure copy; Retry Tried status returns to 302:2003. Heading was shortened to prevent overlap. |
| Liked-status read failure | PASS: 411:563 has separate failure copy; Retry Liked status returns to 302:2003. Heading was shortened to prevent overlap. |
| Save mutation failure | PASS: 411:383 says save was not confirmed, Passport is unchanged, no service was called, and release behavior has no dedicated retry. Back to beer returns to 302:2003; Return to Discover returns to 302:1947. |
| Detail Back by origin | PASS: fresh Present clicks returned Browse detail 417:360 → 417:330; Passport detail 417:550 → 302:2120; personal-collection beer detail 417:735 → 302:2350; catalog-collection beer detail 417:902 → 339:328. The main search result detail returns to Discover 302:1947. |
| Saved-confirmation return by origin | PASS: Present clicks on 417:465, 417:655, 417:840, and 417:1007 returned respectively to Browse 417:330, Passport 302:2120, personal collection 302:2350, and catalog detail 339:328. The main Saved frame 302:2053 has separately verified Back to Discover and View Passport routes. |
| Save happy path | PASS: Mark tried opens Saving; the reviewer explicitly chooses simulated continuation to Saved. Saved returns to Discover or View Passport. No automatic timer or network confirmation is implied. |
| Narrow frame | PASS with limitation: 320 px-wide detail frame 417:1145 keeps the detail actions visible and the four custom tab labels within the frame. The [narrow Present frame](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=417-1145&page-id=302%3A1737&starting-point-node-id=417%3A1145&show-proto-sidebar=1) was visually inspected. |
| Large-text frame | PARTIAL PASS: 390 × 890 frame 417:1183 shows the hero, heading, body copy and primary action without text overlap; secondary actions sit lower in the scroll content and were not individually clicked in this viewport review. No system accessibility setting was changed. |

**App-source evidence (not a Present or service result)**

At the pinned `release/2.0` SHA, source behavior recorded in the existing audit is: Like can create the user-beer record; Unlike clears the liked flag; removing Tried deletes the record; beer and Tried/Liked status reads have separate retry paths; native Share is app behavior; save mutation failure has no dedicated retry control. These source contracts explain the design labels but are not re-executed here.

**Simulator / backend evidence**

NOT RUN. No network request, simulator, or backend result is claimed. All Figma Like/Tried/save results and any collection counts/progress are simulated examples. No award is server-confirmed. The proposed timeout / Check Passport recovery remains separate from verified release behavior.

### Prototype interaction repair note

Present clicks exposed stale inherited reactions on nested button-label instances: visible Remove Tried, Like, Unlike, and retry controls could be intercepted by prior grayscale or save destinations even when the outer button’s editor connection looked correct. The affected Day button instances were detached and their inherited label reactions removed; the save-failure Back to beer and Return to Discover labels received the same repair. The repaired transitions listed above were clicked again in Present. This is why the evidence table records both editor wiring and Present clicks rather than treating the connection panel as proof of interaction.

### Remaining limitations

- Simulated states do not perform app mutations and cannot confirm record creation/deletion, query retry success, collection completion, or awards.
- Large-text review is a visual specimen only; secondary-action clickability at operating-system text scaling is not established.
- Night styling is a separate review item and is not included in this Day continuation.
- The grayscale journey was not changed in this continuation; its existing evidence and audit rows remain separate.

### Origin-specific save-failure routing follow-up — 2026-12-10

A final structural read found stale inherited label reactions on each cloned save-failure frame. Those child reactions could route to the shared Saving frame even though the outer buttons had source-specific targets. The eight visible buttons were detached from their component instances, stale child reactions cleared, and the secondary labels corrected to name their true origin. This repairs the source context while keeping the failure copy aligned with release behavior (save not confirmed; no dedicated retry control).

| Failure frame | Back to beer detail | Secondary return |
|---|---|---|
| Browse `417:493` | `417:360` | Return to Browse `417:330` |
| Passport `417:683` | `417:550` | Return to Passport `302:2120` |
| Personal collection `417:868` | `417:735` | Back to collection `302:2350` |
| Discover catalog collection `417:1035` | `417:902` | Back to catalog `339:328` |

**Present results:** clicked Browse failure → Back to beer → Browse-origin beer detail (PASS); Browse failure → Return to Browse (PASS); Passport failure → Return to Passport (PASS); personal-collection failure → Back to collection detail (PASS); catalog failure → Back to catalog detail (PASS). Main Search/Discover save failure `411:383` → Back to beer `302:2003` and Return to Discover `302:1947` also passed after its label reaction repair. The three source-specific Back-to-beer routes outside Browse have correct editor destinations and cleared inherited label reactions, but were not separately clicked in Present; treat those as **editor-wired**, not Present-verified.

Present starts: [Browse save failure](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=417-493&page-id=302%3A1737&starting-point-node-id=417%3A493&show-proto-sidebar=1) · [Passport save failure](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=417-683&page-id=302%3A1737&starting-point-node-id=417%3A683&show-proto-sidebar=1) · [Personal-collection save failure](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=417-868&page-id=302%3A1737&starting-point-node-id=417%3A868&show-proto-sidebar=1) · [Catalog save failure](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=417-1035&page-id=302%3A1737&starting-point-node-id=417%3A1035&show-proto-sidebar=1).

No backend/simulator call occurred; failures and returns remain illustrative Figma behavior.


## Follow-up: fresh Like hit-area and save-failure return verification (2026-12-11)

This follow-up supersedes the earlier unverified Like hit-area and the three source-specific save-failure Back-to-beer rows in the prior Present-results section. It records clicks in a fresh Chrome Present tab after removing stale inherited reactions from the nested Like label. The Figma state remains an illustrative prototype: Present does not create or inspect a real user-beer row, and no simulator/backend was run.

### Fresh Present route and Like checks

| Check | Result and evidence |
|---|---|
| Fresh Day Home → Discover → main Orchard Amber detail | **PASS, Present clicked.** Started at Day Home [302:1818](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-1818&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1), clicked “Discover a beer” to Day Discover [302:1947](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-1947&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1), then “View beer” to Orchard Amber Day detail [302:2003](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-2003&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1). |
| Like button body | **PASS, Present clicked.** Body hit area on 302:2003 navigated to Day Liked [411:420](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=411-420&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1); the frame visibly shows the illustrative liked state and Unlike control. |
| Like label | **PASS, Present clicked after repair.** The Like label on 302:2003 now reaches the same 411:420 state. Previously the nested label reaction intercepted the parent action and routed to grayscale 302:2282. In the editor, the Like control instance was detached and the stale child-label reaction removed while retaining the parent reaction; the repaired label was then clicked in Present. [Editable source control](https://www.figma.com/design/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=346-338&page-id=302%3A1737) |
| Unlike | **PASS, Present clicked.** From the Day Liked state, clicking Unlike returns to main Day detail 302:2003. The visible control/state matches the pinned source contract’s “clear liked flag” outcome. |

### Pinned app-source contract versus prototype observation

The app behavior recorded from the pinned `release/2.0` source SHA `349950abbbe7ccb77fd79a4f4f5212cdbd83717f` is: Like may create a user-beer record with the liked flag set; Unlike clears only that liked flag (so a pre-existing Tried value is retained); removing Tried deletes the user-beer record. This source contract is distinct from Present evidence. In this prototype, Like reaches the “Liked” illustration and Unlike returns to detail; it does **not** prove record creation, the stored Tried/Liked fields, or persistence. No simulator/backend check was run.

### Source-specific save-failure Back-to-beer checks

Each check began in a fresh in-prototype failure frame and clicked its visible “Back to beer” control in the same fresh Present session. All three are **PASS, Present clicked**:

| Save-failure origin | Clicked return destination | Result |
|---|---|---|
| Passport failure [417:683](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=417-683&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1) | Passport-origin detail [417:550](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=417-550&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1) | **PASS.** Returned to detail with “Back to Passport” source control. |
| Personal collection failure [417:868](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=417-868&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1) | Personal-collection-origin detail [417:735](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=417-735&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1) | **PASS.** Returned to detail with “Back to collection” source control. |
| Discover catalog failure [417:1035](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=417-1035&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1) | Catalog-origin detail [417:902](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=417-902&page-id=302%3A1737&starting-point-node-id=302%3A1818&show-proto-sidebar=1) | **PASS.** Returned to detail with “Back to catalog detail” source control. |

The preceding row for these three failure returns is now Present-verified and supersedes the earlier editor-wired-only statement. These are prototype navigation results; save remains explicitly simulated and the release save error has no dedicated retry action. No mobile source was modified and no PR was merged.


## Heritage Day continuation — Browse detail Like gap and rollout handoff (2026-12-11)

### Branch baseline comparison

The mobile repository is on `release/2.0` at `639d747649de342a7eef15b4f37734a30ddf4f5f`; requested baseline `349950abbbe7ccb77fd79a4f4f5212cdbd83717f` is an ancestor. Since that baseline, the release branch has merged PR #75. Relevant differences: theme palette/aliases now map legacy colors to Heritage Day roles, `palette.ts` removed legacy values, and `docs/heritage-theme.md` clarifies that unmigrated screens use Day aliases and will not adapt to Night. The `BeerScreen.tsx` delta is formatting; no change to the Like/Tried/Share behavior contract was identified. No mobile files were changed in this task.

### Fresh Present checks and current status

Fresh Chrome Present began at Home (302:1818) → Discover (302:1947) → Orchard Amber detail (302:2003). Main detail Like was clicked on its body and label; both reached visibly Liked (411:420). Unlike body and label returned to 302:2003. The displayed Tried state is an illustrative prototype state. Source contract at the pinned release SHA allows Like to create a user-beer record; Unlike clears liked while retaining Tried; removing Tried deletes the user-beer record. Present does not demonstrate persistence or a real record.

From the personal collection detail (417:735), clicking the beer Like label reached grayscale frame 302:2282. The Browse path was then entered naturally from Discover, switched to Browse (417:330), and opened its detail (417:360); clicking Like label likewise reached grayscale 302:2282. This is a **FAIL / unresolved prototype interaction** from those cloned entry points. Editor inspection showed a detached button parent with a Day-liked reaction but the nested Label still had its own stale reaction. The attempted editor interaction-panel click did not remove it; do not treat the parent wiring as a repair or restore component linkage to mask the defect. Both the personal collection and Browse Like controls need the child reaction removed or a safe shared control rebuilt, then body and label retested in Present from their real origins. Main entry point Like/Unlike passes; cloned-origin Like does not.

Home → Discover → main detail → Mark tried opened Saving (302:2037); its reviewer-facing simulated continuation led to Saved (302:2053), then Passport (302:2316). Saving has no automatic timer; the reviewer chooses the simulated outcome. Saved copy disclaims server confirmation, collection progress, and badge awards. Passport → My collections → personal detail (302:2350) was inspected; its sample 2/4 state is explicitly illustrative. My badges is a distinct Passport destination. Browse was inspected at 417:330; its list is labelled sample/no live catalog. Catalog detail (339:328) remains a separate destination from personal collection detail (302:2350); the separate catalog loop was not freshly click-tested during this continuation.

Source-specific Back-to-beer checks in the preceding 2026-12-11 table are Present PASS for Passport failure 417:683 → Passport-origin detail 417:550; personal collection failure 417:868 → detail 417:735; and catalog failure 417:1035 → detail 417:902. Existing audit evidence separately records the main Discover and Browse return paths. These are prototype navigation results. The app save operation, server state, persistence, awards, and native share remain untested here.

### Evidence classification

- **Present clicks this continuation:** main Home → Discover → Orchard Amber; main Like body and label; Unlike body and label; simulated Mark tried → Saving → Saved → Passport; personal collection beer Like label (wrong grayscale target); Browse detail Like label (wrong grayscale target); three source-specific save-failure Back-to-beer paths listed above.
- **Editor wiring only / not clicked this continuation:** other links and clone controls not named above, including the catalog collection loop and secondary collection actions.
- **Release source contract:** pinned `release/2.0` commit `349950abbbe7ccb77fd79a4f4f5212cdbd83717f`, with branch comparison above. Source behavior is not a Figma or backend observation.
- **Prototype simulation:** Like/Tried/save state illustrations, confirmation, collection progress, and awards. No simulator or backend was run. Native sharing, system text scaling, persistence, backend behavior, and live awards remain app/device verification.
- **Responsive specimens:** prior audit’s 320 px and large-text specimen results remain as recorded: the 320 px detail specimen showed visible detail actions and the four custom tabs; the 390 × 890 large-text specimen showed no overlap in hero/heading/body/primary action, while secondary actions were lower in scroll and not individually clicked. These are Figma frame observations, not OS text scaling or access-device verification.

### Visual and asset handoff

The current Day Home and beer-detail artwork placements are the pilot treatment proposed for Frank’s visual review: Lighthouse Coast Day source 2187 × 528 px RGB/no alpha, Home slot 302 × 72 design px FIT/no crop; detail banner X=0/Y=84 at 390 × 94 FIT/no crop. Standard Pint is 1920 × 1280 px RGB/no alpha, detail X=218/Y=84 at 148 × 99 contain/no crop, above the banner. Its opaque cream backing is visibly bounded against the hero; proposed treatment is retain the 1 px `#93846C` outline and review a transparent cutout or a tightly matched cream matte before wider rollout. The pilot’s primary surfaces, cards, borders, type, navigation, and buttons use the Heritage Day styling visible in Home, Discover, detail, Passport, and collection frames. Detached nested controls remain a maintainability cost; after fixing these reaction conflicts, define a small documented button pattern that keeps hit area and label under one tested action without reintroducing inherited reactions.

### Prioritized rollout from the 52-row matrix

Do not expand the current pass to all remaining screens. Deliver each batch as a reviewable Figma slice with Present clicks from real entry points and body/label coverage for interactive controls.

| Priority / batch | Screens and states | Dependencies and assets | Decisions / acceptance |
|---|---|---|---|
| P0 — repair pilot + shared Day foundation | Repair Browse and personal-detail Like label reactions; Home, Discover search/browse, catalog entry/detail, core tabs and cards. Includes H-01–07, D-01–08, C-01–05. | Finish current Lighthouse/pint asset treatment; reuse Heritage Day color/type/surface/card/button/tab rules from Home and main detail. Preserve distinct 302:2350 personal and 339:328 catalog loops. | Frank: Home “See your badges” shortcut semantics vs mixed Passport content. Recommendation: label the destination “My Passport” or split shortcuts; “My Passport” preserves destination and reduces promise mismatch. Acceptance: natural Home→Discover; search/browse/catalog loops; label/body both reach correct detail/state; no inherited grayscale reaction. |
| P1 — detail and save recovery | B-01–11, S-01–04: untried/tried/liked/removed, read failures and separate retries, Share, simulated Saving/Saved, definitive save failure and proposed ambiguous timeout. | Reuse repaired Day detail hero, status controls, error/saving cards, source-aware Back controls. Lighthouse/pint only where approved. | Frank: remove-Tried semantics when Liked; release deletes the whole user-beer record, so do not imply Like survives. Recommend explicit “remove record” state consistent with source. Frank/server: whether to add timeout/Check Passport recovery; it is a proposal, current release save error has no dedicated retry. Share is a visual native-share approximation. Acceptance: every source route returns to its own origin; app/device verifies native share and source mutation separately. |
| P1 — Passport and collection loops | P-01–06 and collection-related C rows: Passport Tried/Favorites, My collections, My badges, personal collection detail, earned badges, loading/error/read states. | Reuse Day Passport nav, collection and badge cards, status chips, scroll layout. Depends on API truth for ownership/progress/awards; sample values clearly marked illustrative. | Frank: Home shortcut wording; decide badge visibility only for server-confirmed earned awards. Keep personal collection detail distinct from catalog collection detail. Acceptance: separate natural loops, source-aware return, no sample count presented as live progress. |
| P2 — browse taxonomy and Updates | U-01–02 plus Discover category/brewery and any associated rows: Updates list and empty/loading/error; category and brewery browse/detail. | Reuse Discover search field, filter chips, result cards, scroll and tab pattern. Requires taxonomy and Updates feed contracts; artworks only if supplied/approved. | Frank: Activity vs Updates label (recommend match product vocabulary after audit; do not change source behavior in the prototype without decision). Acceptance: filter/query clear behavior and result routes clicked; empty/error states distinct. |
| P2 — social and profile | R-01–06: friends, search users, friend profile, private profile 202, request/status states; profile/account entry. | Reuse Day avatar/profile cards, buttons, privacy/error surfaces, tabs. Depends on friend request, relationship, and privacy contracts; no new art required absent supplied assets. | Frank: privacy copy and relationship actions. Acceptance: private profile never exposes restricted data; friend/request states have explicit, source-correct outcomes. |
| P3 — auth, setup, update-required and OS returns | A-01–02 and X-01: login/signup/complete profile, Update Required, native Share, system back/deep links. | Reuse Day form fields, error and confirmation surfaces; add platform-safe-area specimens. Requires auth/provider error and remote update policy; native OS/device checks. | Frank: any new copy or platform route policy. Acceptance: Present covers proposed paths; simulator/device separately validates auth, native share, system back and deep links. |

**Separate follow-on: grayscale parity.** The Heritage Day pilot does not complete parity with the grayscale source flow. Before rolling each batch beyond Day, compare every control/state in the 52-row matrix against the corresponding grayscale entry and return paths. Acceptance is a row-by-row parity record, including both hit area and nested label, with prototype-only deviations explicitly tagged.

**Separate follow-on: Night treatment.** Night is not complete or inferred from Day alias work. The release branch now documents legacy aliases as Day-only; earlier audit/design notes refer to Night semantic values, so ownership/approval is not settled. Recommend Frank confirm the Night token source and contrast targets before design. Then build tokens and a single representative screen, test contrast and artwork contrast, and expand only after review.

### Product decisions for Frank

1. Confirm whether Home’s “See your badges” action should open Passport (recommended relabel to “My Passport”) or go directly to My badges.
2. Confirm whether removing Tried should explicitly communicate deletion of the complete user-beer record; release source deletes that record.
3. Decide whether a save timeout gets a new Check Passport/retry recovery; this changes behavior beyond current release and needs server semantics.
4. Confirm Updates vs Activity naming and any product copy that differs from app behavior.
5. Confirm Night token ownership and contrast direction.
6. Review the opaque pint backing treatment (outlined cream matte as shown, or a transparent cutout if an approved source asset becomes available).

### Tool and work log

Figma MCP calls used in this continuation: **16 total** (one session create, two metadata reads, one interaction-context read, twelve screenshot requests); **2 screenshot calls failed** with rate/quota limits. No further Figma MCP edits were attempted after that limit. Chrome Present/editor was used for visible checks; a few CUA operations also failed due unsupported tab-visibility arguments or invalid click targeting, and the nested-label repair remains incomplete as documented. No mobile code, tests, PR merge, simulator, or backend activity occurred.

## Day interaction repair follow-up — 2026-12-11

This section supersedes the preceding unresolved Browse and personal-collection Like-label defect. The saved prototype now aligns each source-specific button body and nested label to one destination.

### Repaired editor wiring and structural readback

Figma MCP inspection found stale grayscale label reactions (302:2282) on the Like control for all four source-specific Day detail clones, and on each corresponding Unlike control. The personal-collection Like parent also had no action. Reactions are repaired; a final structural readback confirmed matching parent/label destinations for Like and Unlike and preserved source-specific Back targets:

| Detail origin | Like body + label | Unlike body + label | Back |
|---|---|---|---|
| Browse 417:360 | Liked 417:396 | Detail 417:360 | Browse 417:330 |
| Passport 417:550 | Liked 417:586 | Detail 417:550 | Passport 302:2120 |
| Personal collection 417:735 | Liked 417:771 | Detail 417:735 | Personal collection 302:2350 |
| Discover catalog collection 417:902 | Liked 417:938 | Detail 417:902 | Catalog detail 339:328 |

No component link was restored to achieve this. The Like/Unlike reactions were set directly on the detached/present controls. This also completed the missing Like parent action on personal-collection detail.

### Fresh Chrome Present results

All checks used new Chrome Present tabs, beginning at Home where noted.

| Natural path / control clicked | Result |
|---|---|
| Home 302:1818 → Discover 302:1947 → Browse 417:330 → Orchard Amber 417:360; click Like label | PASS → visibly liked Browse detail 417:396. |
| Same natural Browse path in a separate fresh tab; click Like button body | PASS → 417:396. |
| From those Browse liked states, click Unlike label and body in separate tabs | PASS → unliked Browse detail 417:360. |
| From Browse detail, click Back to Browse | PASS → Browse list 417:330. |
| Home → Passport 302:2120 → My Passport 302:2316 → Coastal Classics 302:2350 → Orchard Amber 417:735; click Like label | PASS → visibly liked personal detail 417:771. |
| Same natural personal-collection path in a separate fresh tab; click Like button body | PASS → 417:771. |
| From personal liked states, click Unlike label and body in separate tabs | PASS → unliked personal detail 417:735. |
| From personal detail, click Back to collection | PASS → 302:2350. |
| Discover 302:1947 → Browse 417:330; click “Browse: styles & collections” | Initially no navigation. This visible catalog-entry control had no editor reaction. It is now wired to 302:1924 on both parent and nested label and was clicked in a fresh Present tab: PASS → Collections 302:1924. |
| Catalog loop in a separate fresh tab: Home → Discover, scroll to bottom, click Discover tab → Collections 302:1924; click View collection → catalog detail 339:328; click ‹ Discover | PASS → 302:1924. Catalog detail remains distinct from personal collection detail 302:2350. |

The two fresh Browse journeys, two fresh personal-collection journeys, the catalog loop, and the new catalog-entry check used six fresh Chrome Present tabs. The catalog/list values and all liked states remain prototype samples, not service results.

### Preserve source behavior and decisions

No remove-Tried control or copy was changed in this repair. Its “Tried record removed” messaging remains consistent with pinned release source behavior: removing Tried deletes the user-beer record; do not imply that Like remains stored on that record. No mobile code, tests, Night tokens, or timeout-recovery behavior changed. The opaque pint backing with a 1 px #93846C outline remains a proposal for Frank’s visual review, not an approved permanent treatment. Night tokens and timeout recovery stay with their separate product decisions.

### Remaining observations and limits

No Like/Unlike nested-reaction defect remains in the four inspected source-specific Day detail clones. Present clicked both button body and label for Browse and personal collection Like and Unlike; the Passport and catalog clone pairs were structurally checked after repair but not separately body/label-clicked in Present. Their source-specific Back targets were structurally confirmed; fresh Present clicking of the Passport and catalog beer-detail Back controls is not claimed by this follow-up. Existing simulated-state, persistence/backend, native-share, OS text scaling, and award limits remain as stated above.

A visual follow-up remains: the reviewer label, Back link, and title on My Passport / collection detail are tightly stacked at the top of their frames. This interaction repair did not change those layouts.

### Tool log for this follow-up

- Figma MCP: 13 calls total (11 successful, 2 failed edit attempts, no quota-blocked call). First edit attempt was rejected because the NODE reaction omitted transition (validator: Required value missing at [0].action.transition). Second attempt returned: “Please update the actions field instead of the action field in order to prevent data loss.” The edit succeeded after supplying the reaction actions array with transition: null. No rate/quota error occurred.
- Chrome Present: six fresh tabs covering the paths above. Browser screenshots were used for routine checks; Figma MCP was used for targeted edits and structural reads.


## Passport and collections follow-up — 2026-12-11

This section supersedes earlier Passport/catalog interaction verification limits and the prior “tight header” note. It reports structural Figma inspection separately from Chrome Present clicks. It also starts the bounded Passport and collections design batch; the matrix below records what the existing Day frames cover and what still needs a Day state design.

### Current release source and behavior boundary

The working mobile checkout is clean on `release/2.0` at `639d747649de342a7eef15b4f37734a30ddf4f5f`. The earlier audit SHA `349950abbbe7ccb77fd79a4f4f5212cdbd83717f` is an ancestor. The release branch has advanced through PR #75; relevant theme docs now say legacy aliases are Day-only and will not adapt to Night. The Like/Tried/Share contract relevant here is unchanged: Like posts an upsert with `liked=true` and can create a user-beer row; Unlike writes `liked=false` and retains the row’s Tried field; removing Tried deletes the user-beer row. No mobile code was changed in this design continuation.

### Interaction pattern and structural readback

Cloned detail controls repeatedly carried nested label reactions that could override the larger visible action. The reusable Figma pattern is now:

1. Put one click reaction on the complete outer button hit area, with the per-source destination set on that button instance.
2. Keep the nested label reaction-free. A click on the label then bubbles to the outer hit area and cannot invoke an inherited older destination.
3. After cloning, inspect the parent and child reaction lists; test both the button body and label in Present before treating the clone as verified.
4. Keep source-specific button instances detached where needed to prevent component-level inherited reactions. Do not reconnect a clone to an old component reaction merely to restore a component link.

In the four unliked and four liked Day detail frames, nested label reactions were cleared from the Mark tried/Tried, Like/Unlike, and Share controls (24 label nodes total). Outer control reactions were retained, including each source-specific state and Share destination. Back labels had no nested reaction; the parent Back reactions remain source-specific. No component links were restored. Several source-specific buttons remain detached; the exact count of detached nodes was not re-measured. A maintainable follow-up is to create a reaction-free shared button component and apply a single outer reaction per instance, then regression-test each source route.

### Chrome Present: fresh source-origin detail checks

These checks began in two new Chrome Present tabs at Home after the parent-only pattern was applied. “Destination” is the visible Present frame URL after the click.

| Source frame / natural entry | Clicked control | Destination | Result |
|---|---|---|---|
| Home `302:1818` → Passport tab → Passport `302:2120` → View beer → Passport-origin detail `417:550` | Like label | Liked Passport detail `417:586` | PASS, visible detail remains Orchard Amber and shows Unlike. |
| `417:586` | Unlike button body | Passport-origin detail `417:550` | PASS, shows Like. |
| `417:550` | Like button body | `417:586` | PASS. |
| `417:586` | Unlike label | `417:550` | PASS. |
| `417:550` | Back to Passport button | Passport list `302:2120` | PASS, returns to the Passport Tried origin. |
| Home `302:1818` → Discover CTA `302:1947` → Discover tab → catalog list `302:1924` → View collection → catalog detail `339:328` → Orchard Amber row → catalog-origin detail `417:902` | Like label | Liked catalog detail `417:938` | PASS, shows Unlike. |
| `417:938` | Unlike button body | Catalog-origin detail `417:902` | PASS, shows Like. |
| `417:902` | Like button body | `417:938` | PASS. |
| `417:938` | Unlike label | `417:902` | PASS. |
| `417:902` | Back to catalog detail button | Catalog detail `339:328` | PASS, returns to the global catalog collection. |

The Browse-origin detail was also rechecked after clearing its nested reactions in a fresh Home-started Present tab: Home `302:1818` → Discover `302:1947` → Browse `417:330` → Orchard Amber → detail `417:360`. Like label `417:360` → liked `417:396`; Unlike body `417:396` → unliked `417:360`; Like body `417:360` → `417:396`; Unlike label `417:396` → `417:360`; Back `417:360` → Browse `417:330`. All five results passed after the parent-only pattern was applied.

The personal path was also re-entered naturally after the header edit: Passport `302:2120` → My Passport `302:2316` → Coastal Classics View → personal detail `302:2350` → Orchard Amber row → personal beer detail `417:735`. Like label `417:735` → `417:771`; Unlike body `417:771` → `417:735`; Like body `417:735` → `417:771`; Unlike label `417:771` → `417:735`; Back button `417:735` → personal collection detail `302:2350`. All five results passed. This personal path and the catalog path remain separate.

The first attempted Passport Present label click left a black canvas and unchanged frame URL `417:550`; it was inconclusive. A fresh session with the action controls fully scrolled into view then passed all body/label checks and Back. Treat the first capture as a transient verification anomaly, not as a confirmed interaction failure.

### Header spacing and responsive specimen evidence

The My Passport header in `302:2316` is now stacked with the reviewer label at y=51, Back at y=70, and “My Passport” at y=98. Personal collection detail `302:2350` uses reviewer label y=51, Back y=73, and title y=104. The two screens were viewed in Present after the spacing edit; the reviewer note, Back link, and title are individually legible with no visible overlap.

The existing Figma specimens demonstrate only these frame behaviors:

- **320 px detail specimen `417:1145`:** on first view, lower actions sit below the visible viewport. A vertical scroll reveals Mark tried, Like, Share, the approximation note, and the four bottom tabs. The controls are reachable and fit the 320 px frame width. This does not demonstrate native device text scaling.
- **Large-text specimen `417:1183` (390 × 890):** after the layout repair, the full reviewer note `Prototype only · Share opens a visual native-share approximation.` is readable in two lines below Share, with no visible overlap with the Share button or bottom navigation. Top and lower-action scroll views were checked in Chrome Present. This static specimen does not prove operating-system text scaling or device accessibility.

The Day detail screens identify Share as a visual native-share approximation; there was no operating-system share sheet, persistence, backend, or live award check.

### Passport and collections matrix reconciliation

This is a row-level update to the existing 52-row matrix. “Grayscale” describes the earlier clickable source copy; “Day” describes the editable Heritage interactive pilot. A Present result is not inferred from a matching editor reaction.

| Matrix row | Grayscale source comparison | Release/2.0 source comparison | Day frame/state and evidence | Status / remaining Day work |
|---|---|---|---|---|
| P-01 Tried/Favorites selector | Grayscale Passport `2:42` demonstrates Tried; the selected Favorites segment/list is not shown in the audited specimen. | YourBeersScreen has separate Tried and Favorites selections/queries. | Day Tried `302:2120`; Favorites selector/populated list `557:996`; Favorites-origin unliked/liked beer detail `557:1076`/`557:1097`; successful empty Favorites `560:1052`. Fresh Present from Passport to Favorites, beer, Like/Unlike body+label, Back, and empty example was clicked; Back returns to Favorites selection. | **Day route PASS.** Sample list is illustrative/session-only; no persisted Favorites state is claimed. [Passport](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-2120&page-id=302%3A1737&starting-point-node-id=302%3A2120) · [Favorites](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=557-996&page-id=302%3A1737&starting-point-node-id=302%3A2120). |
| P-02 Passport beer row and return | Grayscale Tried row exists (`2:42`). | A beer row opens Beer detail; Back returns to originating Passport context. | Tried-origin detail `417:550` → liked `417:586` → Back `302:2120`; Favorites-origin detail `557:1076` → liked `557:1097` → Back `557:996`. Present body+label checks passed for Like and Unlike from both source paths. | **PASS** for Tried and Favorites origins. Source destinations stay distinct. [Tried detail](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=417-550&page-id=302%3A1737&starting-point-node-id=302%3A2120) · [Favorites detail](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=557-1076&page-id=302%3A1737&starting-point-node-id=302%3A2120). |
| P-03 Passport loading/error/empty | Grayscale includes successful empty Tried `2:37`; no separate read error specimen was observed. | YourBeersScreen has loading, retryable query/profile error, and distinct successful empty Tried/Favorites results. | Tried empty `302:2070`; Favorites empty `560:1052`; Passport loading `581:1090`; retryable Passport error `581:1131`. Editor links for loading/error Retry to `302:2120` are structural readback only; these two query examples were not clicked in Present. | **PARTIAL.** Empty states are designed; loading/error routes still need Present clicks. Failed read must not look like zero progress or a successful empty. [Loading](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=581-1090&page-id=302%3A1737&starting-point-node-id=302%3A2120) · [Error](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=581-1131&page-id=302%3A1737&starting-point-node-id=302%3A2120). |
| P-04 My collections | Grayscale shows in-progress/complete samples (`37:700`, `37:746`). | PassportCollectionsSections joins collection and badge reads; failed reads must not be represented as “not started.” | Populated Passport dashboard `302:2316`; My collections loading `581:1172`, successful empty `581:1222`, retryable error `581:1272`. Fresh Present from dashboard: loading/body, loading/label, empty/body, error/label routes clicked; each Return/Retry returned to `302:2316`. | **Day states PASS in Present.** Collection samples/counts remain illustrative, server state authoritative. Badge read is separate. [Dashboard](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-2316&page-id=302%3A1737&starting-point-node-id=302%3A2316) · [My collections error](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=581-1272&page-id=302%3A1737&starting-point-node-id=302%3A2316). |
| P-05 My badges | Grayscale badge overview/earned samples (`37:655`, `37:746`) are illustrative. | YourBadgesScreen and Passport badge summary use a distinct server badge read; only successful server results establish empty/earned status. | My badges loading `581:1322`, successful empty `581:1372`, retryable error `581:1422`; natural dashboard controls clicked to all three, and each Return/Retry CTA returned to `302:2316`. Error copy says unavailable does not mean no earned badges. | **Day states PASS in Present.** Awards and sample data are not server verified. [Loading](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=581-1322&page-id=302%3A1737&starting-point-node-id=302%3A2316) · [Empty](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=581-1372&page-id=302%3A1737&starting-point-node-id=302%3A2316) · [Error](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=581-1422&page-id=302%3A1737&starting-point-node-id=302%3A2316). |
| P-06 Passport collection/badge read states | Grayscale shows loaded examples, not source pending/error branches. | Collection and badge reads are distinct; successful empty differs from failed query. | Collection states `581:1172`/`1222`/`1272` and badge states `581:1322`/`1372`/`1422` are separate examples, rooted from dashboard `302:2316`. Present routes and Return/Retry CTAs pass for both families. | **PASS for Day illustrative routes.** Backend reads, retries, and server truth remain untested. [Dashboard](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-2316&page-id=302%3A1737&starting-point-node-id=302%3A2316). |
| C-01 Discover catalog | Grayscale global All Collections `49:417` is separate from personal collections. | AllCollectionsScreen supports loading, successful empty, retryable error, and results. | Catalog list `302:1924`; loading `578:1060`, successful empty `578:1083`, retryable error `578:1106`. Fresh Present: reviewer control label→loading; body→empty; label→error; Back/Try again returned to `302:1924`. | **Day states PASS in Present.** Empty is a successful result example; no live catalog query was run. [All Collections](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-1924&page-id=302%3A1737&starting-point-node-id=302%3A1924). |
| C-02 Personal collection entry/detail/return | Grayscale Passport collection is distinct from global catalog collection. | Passport row opens a personal collection by ID; catalog flow opens global collection detail. | Passport→My Passport `302:2316`→personal detail `302:2350`; personal detail→beer `417:735`→Back `302:2350`; separate catalog route `302:1924`→`339:328`. | **Loaded paths PASS.** Personal collection Back-to-Passport and query-state details are separately represented; query examples remain structural unless named below as Present-clicked. [Personal detail](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-2350&page-id=302%3A1737&starting-point-node-id=302%3A2120) · [Catalog detail](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=339-328&page-id=302%3A1737&starting-point-node-id=302%3A1924). |
| C-03 Collection beer row/detail/return | Grayscale collection rows open shared Beer detail. | Beer detail Back uses navigation context; catalog and personal origins stay distinct. | Personal `302:2350`→beer `417:735`→Back `302:2350`; catalog `339:328`→beer `417:902`→Back `339:328`. Personal query examples: progress loading/error `581:1472`/`581:1525`, beers successful empty/error `581:1578`/`581:1631`. Catalog detail examples: progress loading/error `584:1198`/`584:1251`, beer list successful empty/error `584:1304`/`584:1357`. Only catalog progress error `584:1251` and Retry→`339:328` were clicked; other query routes are editor-wired only. | **Loaded routes PASS; query states PARTIAL.** Keep personal/catalog reads and return targets separate. [Personal detail](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-2350&page-id=302%3A1737&starting-point-node-id=302%3A2120) · [Catalog detail](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=339-328&page-id=302%3A1737&starting-point-node-id=302%3A1924). |
| C-04 Progress/completion | Grayscale `37:700`/ `37:746` show in-progress/complete samples. | Progress is badge/server-derived; completion must not be computed from local Tried state. | Day personal `302:2350` shows 2 of 4 and 50%; its note says sample progress and server provides completion state. | **PASS as labelled prototype sample only.** Counts are illustrative, not live. |
| C-05 Badge award | Grayscale completed state shows an earned-badge example. | Badge award/earned field comes from server; award criteria remain a backend contract. | Day personal detail badge preview and My Passport badges are visibly marked sample/illustrative. | **PASS as labelled sample only.** Live awards are not verified. |

The next Day slice should add the missing P-01/P-03/P-04/P-05/P-06 and C-01/C-02 read states before calling this batch complete. Reuse the Day 4-tab bar, cream canvas, navy action buttons, outlined surface cards, typography, vertical scroll rules, and parent-only button pattern. Grayscale parity remains row-by-row work and is not complete.

### Product decisions and visual proposals

- **Tried removal:** maintain the app’s release wording that the Tried action removes the user-beer record. Do not add copy that implies the Like survives the delete. Any different behavior requires Frank’s decision and a source change.
- **Sample data:** Passport counts, collection progress, earned/not-earned examples, and awards are illustrative. They do not claim saved user data or live server results.
- **Outlined pint backing:** the current outlined cream backing is a pilot treatment proposed for Frank’s visual review. It is not described as approved. A transparent cutout or matched matte would require a suitable source asset and review.
- **Night tokens and save-timeout recovery:** remain separate product decisions and are not changed here.

### Evidence classification and unresolved limits

- **Present-clicked:** Passport-origin Like/Unlike body and label (417:550↔417:586), Passport Back (417:550→302:2120), personal collection-origin Like/Unlike body and label (417:735↔417:771), personal Back (417:735→302:2350), catalog-origin Like/Unlike body and label (417:902↔417:938), and catalog Back (417:902→339:328). My Passport collection View and collection beer rows were followed naturally.
- **Editor structure only:** parent-only reaction pattern and preserved source destinations on all four detail contexts were read structurally. Source-specific browse reactions and detached component status were not fully re-audited in this continuation. Any route not named in the Present table is not claimed clicked.
- **Source contract:** mobile `release/2.0` at SHA `639d747649de342a7eef15b4f37734a30ddf4f5f`; baseline SHA remains the earlier ancestor. No app changes were made.
- **Simulation / device limits:** Figma states and sample counts are prototype illustrations. Persistence, backend mutation behavior, native sharing, live awards, and operating-system text scaling remain app/device verification.
- **Unresolved design gap:** the Day Passport/collection batch is not complete until the source-supported Favorites and loading/empty/error variants in the reconciliation table are designed and Present-checked. The active loaded paths are verified.

### Tool log for this continuation

This continuation used 33 MCP calls total: 16 Figma calls including session creation, 16 GitHub reads/writes, and one running-summary update. Two Figma ID attempts did not complete; both were corrected by setting the pilot page and resolving exact nested label IDs. **No quota/rate-limit error occurred.** Chrome Present used eight fresh tabs, including one initial Passport capture that rendered black and was rerun successfully in a fresh scrolled session. The audit separates Present clicks from structural readback.


### Final Day pilot addendum — Share note and query-state matrix (2026-12-11)

This addendum supersedes earlier matrix/status statements above for the listed rows and the earlier large-text Share-note observation. In 417:1183 the full reviewer explanation, “Prototype only · Share opens a visual native-share approximation,” is readable in two lines under Share without visible overlap. Top and lower-action scroll views were checked in Chrome Present. In 320 px frame 417:1145, scrolling reveals Mark tried, Like, Share, the complete explanation, and the tab bar; no regression was observed. These specimens show visual layout/scroll reachability only, not operating-system text scaling.

#### Matrix row update (source release/2.0 SHA 639d747649de342a7eef15b4f37734a30ddf4f5f)

| Rows | Current Day states and evidence |
|---|---|
| P-01/P-02 | Favorites selector/list 557:996; Favorites empty 560:1052; Favorites detail 557:1076 and liked 557:1097. Natural Passport→Favorites→beer path clicked. Like and Unlike body+label passed; Back returned to Favorites. Tried route 417:550/417:586 returns 302:2120. Sample values remain illustrative. [Favorites Present](https://www.figma.com/proto/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=557-996&page-id=302%3A1737&starting-point-node-id=302%3A2120). |
| P-03 | Tried empty 302:2070; Favorites empty 560:1052; Passport loading 581:1090; retryable error 581:1131. Loading/error Retry links to 302:2120 are editor-wired only; not clicked in Present. |
| P-04/P-06 | My collections loading/empty/error 581:1172/581:1222/581:1272 are distinct from My Badges. All three were clicked from 302:2316; Return/Retry returned to 302:2316. Failed reads are not “not started.” |
| P-05/P-06 | My Badges loading/empty/error 581:1322/581:1372/581:1422 are separate badge-read examples. All three routes and Return/Retry CTAs clicked from/to 302:2316. Error says unavailable does not mean no earned badges. |
| C-01 | Catalog loading/empty/error 578:1060/578:1083/578:1106 clicked from 302:1924; Back/Try again returned there. |
| C-02/C-03 | Personal query examples 581:1472/1525/1578/1631; catalog examples 584:1198/1251/1304/1357. Only catalog progress-error 584:1251 and Retry→catalog detail 339:328 were clicked. Remaining detail query routes are editor-wired. Personal detail 302:2350 remains distinct from catalog detail 339:328. |

Reviewer-only preview controls and explanations are not proposed app copy. App-facing query state text is sample presentation. Server-authoritative reads, saved progress, and live awards were not tested.

#### Source, rollout, and open product decisions

The current app source remains release/2.0 at SHA 639d747649de342a7eef15b4f37734a30ddf4f5f; baseline 349950abbbe7ccb77fd79a4f4f5212cdbd83717f is an ancestor. The branch advanced through PR #75; relevant theme docs updated aliases as Day-only rather than adaptive Night tokens. Relevant behavior remains: Like can create a user-beer record; Unlike clears the liked flag while retaining the row and Tried value; removing Tried deletes the entire user-beer record. No mobile code changed.

Priority rollout: (1) click-test Passport loading/error and any source-supported profile/query branches; reuse Day selector, cards, nav, scroll, and parent-only controls; acceptance: each segment/state opens naturally and Retry preserves selection. (2) finish My collections/My badges and personal collection reads; reuse dashboard cards, keep the two sources distinct; acceptance: fresh Present reads and retries return to correct Passport/collection origins without failed reads looking empty or zero. (3) finish Discover catalog and catalog-detail metadata/progress/member-beer queries; reuse catalog cards/detail shell, keep catalog separate from personal collection; acceptance: each natural route, retry, and beer Back reaches its own origin. No new assets currently expected. (4) reconcile grayscale parity row by row; this pilot does not complete grayscale. (5) Night tokens remain separate review. (6) Save-timeout recovery remains separate. Current release save-error behavior has no dedicated retry; recommend any “Check Passport” reconciliation only if Frank approves a functionality change and source contract is defined.

The outlined cream backing on the opaque pint remains a visual proposal for Frank’s review, not approved artwork. Product choices still open: Home “See your badges” label/destination; showing unearned badge previews in the summary; whether to add status-reconciliation for timed-out saves. Recommend keep truthful current save failure copy until a deliberate product decision. Night tokens remain open.

Verification classification: Present-clicked routes are listed above; editor wiring alone is not counted as a click. No Figma backend simulation, persistence, native share, live awards, device text scaling/accessibility, or grayscale parity completion is claimed.

#### Continuation tool log

This resumed update used 7 GitHub MCP calls (four reads/status checks and audit/PR update calls as a pair, plus one additional reread), one running-summary update, and no new Figma MCP calls in this final reconciliation segment. Total across the full continuation remains approximately 41 MCP calls; no quota/rate-limit blocker occurred. Chrome Present corrections included one initial click on the badge-loading row before the intended badge-error row; the correct error route and retry were then clicked successfully. PR #38 remains open and unmerged.

### Present follow-up — Passport and collection query routes (2026-12-11)

This addendum supersedes the editor-wired-only status for the listed frames. Existing rows P-03 and C-03 in the 52-row matrix now have Present evidence below. Favorites query frames added here are prototype examples for the release's separate Favorites query; they do not assert that app loading/error timing or server data was simulated.

**Current source:** release/2.0 SHA [05ba9fa1d9fe24dc9775668eeff60606755ee482](https://github.com/FrankPizz10/beer-passport/commit/05ba9fa1d9fe24dc9775668eeff60606755ee482). Compared with 639d747649de342a7eef15b4f37734a30ddf4f5f, the branch contains PR #76 and #77; the relevant diff is iOS simulator Swift Package resolution/preflight and artifact-cache recovery in scripts/ios-simulator.sh. No beer, Passport, collection, Like, Unlike, or Tried-removal behavior changed. Current behavior remains: Like may create a user-beer record; Unlike clears liked while retaining the row and Tried value; removing Tried deletes the whole user-beer record. No mobile code was changed here.

#### Clicked routes in Chrome Present

| Natural source | Clicked control | Destination | Result |
|---|---|---|---|
| Passport Tried 302:2120 | Reviewer Passport loading control, body | 581:1090 | PASS; no result is shown until read completes; Tried selected. |
| 581:1090 | Reviewer Return, body | 302:2120 | PASS. |
| Passport Tried 302:2120 | Reviewer error preview, label | 581:1131 | PASS; unavailable does not imply empty/not-started. Tried selected. |
| 581:1131 | Reviewer Retry, body | 302:2120 | PASS; Tried selected on return. |
| Home 302:1818 → Discover → Passport → Favorites 557:996 | Favorites loading preview, body and label (separate clicks) | 625:1234 | PASS both; Favorites visibly selected. |
| 625:1234 | Return to loaded Favorites, body | 557:996 | PASS. Return label click was confirmed in a fresh Present route: 625:1234 → 557:996. |
| Favorites 557:996 | Favorites error preview, body and label (separate clicks) | 625:1265 | PASS both; Favorites remains selected; error is not empty. |
| 625:1265 | Retry loaded Favorites, body and label (separate clicks) | 557:996 | PASS; returns to Favorites origin. |
| Passport → My Passport 302:2316 → personal detail 302:2350 | Progress-loading preview, body; Return CTA, body and label | 581:1472 → 302:2350 | PASS; completion unknown until server read. |
| 302:2316 | Progress-error preview, body; Retry CTA, body | 581:1525 → 302:2350 | PASS; no “not started” implication. CTA label not separately confirmed. |
| 302:2316 | Personal beer-list successful-empty preview, body; Return CTA, body | 581:1578 → 302:2350 | PASS; query succeeded and returned empty. |
| 302:2316 | Personal beer-list error preview, body; Retry CTA, label | 581:1631 → 302:2350 | PASS; summary and beer-list reads are distinct. |
| Home → Discover → Browse → All Collections 302:1924 | Catalog detail loading preview, label | 584:1198 | PASS. |
| 584:1198 | Return to catalog collection, label | 339:328 | PASS. |
| 302:1924 | Catalog progress-error preview, body; Retry CTA, body | 584:1251 → 339:328 | PASS; unavailable progress does not mean not started. |
| 302:1924 | Catalog beer-list successful-empty preview, body; Return CTA, label | 584:1304 → 339:328 | PASS; empty is distinct from error. |
| 302:1924 | Catalog beer-list error preview, body; Retry CTA, body | 584:1357 → 339:328 | PASS; progress summary is a separate read. |

Personal and Catalog query examples preserve different destinations: personal CTAs return to 302:2350; catalog CTAs return to 339:328. Failed reads are not represented as zero progress, “not started,” a successful empty list, or no earned badge.

#### Frame updates and wiring evidence

Favorites loading/error examples were added as 625:1234 and 625:1265, with preview controls 625:1296 and 625:1298. The selector shows Favorites selected; the retry/return parent action targets populated Favorites 557:996, while Tried targets 302:2120. The outer button owns the click reaction and its label has no reaction. Existing Personal and Catalog state CTAs retain the parent-only pattern. These are editor-structure observations; the destinations in the table are separate Present clicks.

Chrome Present exposed that the reviewer-only query explanation overlapped the state title in four Personal query frames and four Catalog query frames. Those eight duplicate notes were removed; reviewer labels remain on Return/Retry buttons. This structural edit is saved. A post-edit Present visual recapture of these eight frames remains open, so the visual repair is not claimed verified yet.

#### Evidence limits and open defects

- Favorites loading Return body and label both pass to 557:996. Favorites error preview body/label and Retry body/label both pass.
- **Post-edit visual evidence:** Chrome Present screenshots of progress-error Personal 581:1525 and progress-error Catalog 584:1251 show unobstructed titles and no duplicate reviewer note. Direct Present navigation to the other six frames was attempted, but the capture remained in Figma’s black loading view; their title layout remains not visually confirmed. The text-note removal itself is structurally confirmed for all eight.
- **Present-clicked:** only rows and exact controls named in the table. The remaining Passport list/detail query route bodies, Retry body/label, and catalog return targets are distinct evidence.
- **Editor wiring:** frame IDs, selected-state fills, parent-only interaction ownership, and the eight removed text nodes were inspected/edited via Figma MCP. Editor wiring alone is not counted as a Present click.
- Prototype read/loading/empty/error states are reviewer examples. No backend state or persistence was exercised. No live awards, native share sheet, OS/device text scaling, grayscale parity, or accessibility behavior is claimed.
- Night tokens, save-timeout recovery, and pint backing remain separate proposals.

#### Tool log for this continuation

This continuation used 11 Figma MCP calls, 16 GitHub MCP calls, and 1 running-summary update (28 total). Two Figma scripting attempts did not return the intended inspection data (missing return and an unavailable nodeRepl identifier); the corrected read succeeded. The clone-placement read found both new Favorites preview controls on the page canvas; they were reparented into the Passport screen body and verified. Two GitHub calls failed schema validation due to incorrect PR parameter names; corrected calls completed the audit and PR updates. No Figma quota/rate-limit blocker occurred. Chrome Present confirmed all requested route destinations listed above. No merge was performed.
