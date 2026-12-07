# BeerPassport Clickable Prototype Build Packet

**Status:** Design-production brief; proposed, not approved screen specification  
**Prepared:** December 7, 2026  
**Scope:** A practical recipe for turning the selected Heritage Passport direction into a reviewable mobile prototype. No app-source changes are requested by this packet.

**Independent Muse review:** Incorporated. Muse found the Home/Passport split and capability guardrails strong, then identified source-agnostic return links, missing states in the flow map, and a save-timeout dead end. The revised packet now makes detail/error/success return to the originating surface, aligns the state inventory and diagram, adds timeout/reconciliation behavior, and sets a 44 pt minimum interactive hit area.

## What this prototype must prove

Build one click-through prototype that lets a first-time or returning user:

1. Understand the app’s promise and start discovery from Home.
2. Search or browse, recognize a result, and open a beer.
3. Mark the beer Tried and understand that it was saved.
4. Recover from a beer-load failure without losing the way back.
5. Find the saved record in Passport.

The prototype must also show how the existing Activity/Notifications destination remains reachable (recommended user-facing label: **Updates**), how an existing collection can be entered without promising unsupported progress rules, and what happens in important loading, empty, and error states. It should feel like a premium personal travel record: warm, composed, and rewarding, without slowing down the main action.

## Evidence and guardrails

- The selected visual direction is Heritage Passport. The CTO liked the five-screen storyboard, which approves continued refinement of the direction, not every label, sample record, color, or tab arrangement.
- PR #63 (`feature/product-redesign-home-discover`) merged to `release/2.0` on 2026-12-07 at `4612e50d4d2e512a2970e8c061f83dc479cedbe6`. It is now the implementation baseline; the visual and navigation proposals in this packet remain subject to the design gates below.
- The existing branch uses four routes: **Home, Discover, Activity, Passport**. For this prototype, keep the same destinations and order, but show the notification route with the proposed label **Updates**. Preserve its current notification behavior. Profile and Settings remain reachable from a stable account control. The visible label remains for CTO review.
- The detail screen is the known Tried/Liked write path. The prototype can show a saved confirmation only after the save succeeds in the imagined flow. Do not invent collection progress, badge awards, friend activity, notes, ratings, Want-to-Try, nearby venues, or recommendations.
- A failed beer read already has retry behavior. The redesign should improve the explanation and return path, not imply there is no current recovery feature.
- Device appearance is followed by the app, but dark theme colors are placeholders. Show dark appearance as a visibly unfinished option or include a separately labeled dark concept page for review. Do not present the light palette alone as a complete system.
- Any named beers, counts, progress, notifications, or users used in prototype frames must be labeled **Illustrative data** until replaced with approved catalog fixtures. Do not put generated label art or unlicensed photography in the prototype and later mistake it for production art.

## Tool recommendation and setup

Use **Penpot** if the goal is a cost-first shared click-through prototype. Use **Figma Starter** instead if the team already has a working file or the reviewer is more comfortable there. Do not subscribe to a paid tier for this phase. Keep the three strategy documents in Google Drive as the decision record; the design file is for flows, frames, components, and prototype links.

Create one file named `BeerPassport — Heritage Prototype` with these pages:

1. `00 Read Me` — goal, prototype status, and how to preview.
2. `01 Flow` — the main success path and recovery path below, including all state variants.
3. `02 Low Fi` — the required frames in grayscale before styling.
4. `03 Heritage Light` — approved-direction exploration; proposed token values remain labeled proposal.
5. `04 Heritage Night — Proposal` — separate dark appearance exploration, not approved.
6. `05 Components` — reusable button, beer row/card, tab bar, stamp state, retry panel, and card.
7. `06 QA States` — loading, empty, error, success, focus, and text scaling notes.

If starting in Figma, use its built-in prototype links and share a view-only link for review. If starting in Penpot, use its Prototype mode to connect interactions and share a view-only link. Keep the editable source in the team-owned account. Export a small PDF only when an offline review is useful; the interactive prototype remains the main artifact.

## Frame recipe

Use one consistent phone canvas: **390 × 844 px** as a design frame, with system safe areas respected. These dimensions are a working prototype convention, not a device guarantee. Use a 4/8-point spacing rhythm, 20–24 px side margins, and components large enough for comfortable one-handed tapping. Check a second narrow frame before calling the layout responsive.

Make these frames in `02 Low Fi` first. Give each frame the exact name below so links and feedback can refer to it unambiguously.

| Frame | Purpose and required content | Main tap / destination |
|---|---|---|
| `01 Home` | One shared Home frame with a state variant, not two separate screens. Show a short welcome and dominant **Find a beer** action. If and only if verified progress exists, replace a secondary browse entry with one **Continue** prompt; when no progress exists, do not leave a fake empty placeholder. Keep Passport lists/counts off Home. | Find a beer → `02 Discover — Browse`; verified Continue → `09 Collection — Detail` (dependency labeled) |
| `02 Discover — Browse` | Search field for name/brewery/style; supported browse shelves; four-tab bar. Do not show unsupported filters as working controls. | Search → `03 Discover — Query`; result/shelf item → `04 Beer — Detail`; tab destinations stay globally available |
| `02B Discover — Browse Loading` | Browse skeleton with stable search field and tabs. | Success → `02 Discover — Browse`; failure → `02C Discover — Browse Error` |
| `02C Discover — Browse Error` | Explain browse did not load; offer Retry and keep search entry visible. | Retry → `02B Discover — Browse Loading` |
| `02D Discover — Browse Empty` | Use only when the browse endpoint returns no shelves/results; explain what can still be searched. | Search → `03 Discover — Query`; Retry only if the empty result is actually retryable |
| `03 Discover — Query` | Typed query, clear control, results list with brewery/style and ABV only when known, image/fallback treatment, and visible back path. Prototype query text is illustrative. | Loading → `03B Discover — Query Loading`; result → `04 Beer — Detail`; no results → `03C Discover — Query Empty`; request failure → `03D Discover — Query Error` |
| `03B Discover — Query Loading` | Search results skeleton; retain query and filter state. | Success → `03 Discover — Query`; failure → `03D Discover — Query Error` |
| `03C Discover — Query Empty` | Say no matches were found; offer edit query and browse. Preserve the search term. | Edit → `03 Discover — Query`; browse → `02 Discover — Browse` |
| `03D Discover — Query Error` | Explain that search failed, keep query/filter context, show Retry and browse/back. | Retry → `03B Discover — Query Loading`; browse/back → `02 Discover — Browse` |
| `04 Beer — Detail` | Known beer name and verified metadata only; no invented facts; one primary **Mark tried** action; existing Like control if it is represented accurately; share remains secondary. Artwork has a deliberate fallback. | Mark tried → `05 Tried — Saving` |
| `04B Beer — Loading` | Skeleton/placeholder hierarchy, stable header/back route, no fake content. | When loaded → `04 Beer — Detail`; request failure → `04C Beer — Error` |
| `04C Beer — Error` | Copy: **We couldn’t load this beer.** Supporting line: **Check your connection and try again.** Primary Retry; secondary Back to previous screen; calm original line illustration; app navigation stays available. | Retry → `04B Beer — Loading`; Back → exact source frame with context restored |
| `05 Tried — Saving` | Temporarily show progress on the pressed action; prevent duplicate taps; do not show earned stamp before success. Include a timeout/error path so a slow request cannot trap the user. | Confirmed success → `06 Tried — Saved`; definitive failure or no response by timeout → `05B Tried — Save Not Confirmed` |
| `05B Tried — Save Not Confirmed` | Preserve beer context; do not claim saved or unsaved if response was ambiguous. Say: **We couldn’t confirm that save. Check your Passport before trying again.** Offer **Check Passport** first; permit retry only after current Tried state is reconciled. | Check Passport → `07 Passport — Tried` with refresh/reconcile; confirmed absent → allow retry; beer detail → `04 Beer — Detail` with state refreshed before enabling Mark tried |
| `06 Tried — Saved` | Compact celebratory passport stamp with explicit **Earned** state, beer title, and one next action. Do not claim a collection/badge changed unless confirmed. | View Passport → `07 Passport — Tried`; Continue → same source frame |
| `07 Passport — Tried` | Personal record header; total only when the endpoint/source confirms it; Tried/Favorites switch; collection and award sections only if backed by evidence. This is a lasting record, not a second Home dashboard. | Beer row → `04 Beer — Detail`; collection card → `09 Collection — Detail`; tab Home → `01 Home` |
| `07B Passport — Loading` | Loading state for totals/list with tabs and header stable. | Success → `07 Passport — Tried`; no records → `07C Passport — Empty`; failure → `07D Passport — Error` |
| `07C Passport — Empty` | Explain that the passport is ready for its first Tried entry; one action to Discover. | Discover → `02 Discover — Browse` |
| `07D Passport — Error` | Explain that the record did not load; preserve selected Tried/Favorites tab; offer Retry. Do not show an empty state for failed requests. | Retry → `07B Passport — Loading` |
| `08 Updates — Notifications` | Existing Activity/Notifications concept with the proposed **Updates** label; unread/read state only if the behavior is verified; empty state; clear friend/profile entry. No chronological friend feed or invented event types. | Notification → existing destination placeholder; tab Passport → `07 Passport — Tried` |
| `09 Collection — Detail` | Use only as an optional dependency prototype. Show a description/rule only if verified; otherwise mark the content **Needs server confirmation** and do not simulate completion. | Beer entry → `04 Beer — Detail`; back → source screen |

Every beer detail frame carries a `source` prototype variable (browse shelf, search results, Passport list, or collection). Back and error recovery return to that exact source frame and preserve its query/scroll where applicable. On Saved, **Continue discovering** returns to the same source; **View Passport** is always available. Do not hard-code Back to results when the user did not come from Search.

For narrow screens and larger text, let content scroll while preserving the primary action and route back to its source. Do not shrink functional labels to preserve a fixed composition. Use a minimum **44 pt** tap target for interactive controls; visually compact controls still receive that full hit area.

## Prototype connections

Connect the following paths in Prototype mode. Treat the diagram as the interaction source of truth; every state promised in the frame table must appear here or be explicitly marked out of this prototype.

```mermaid
flowchart LR
  H[Home, one frame with New or Returning variant] --> D[Discover Browse]
  H -->|Verified continue prompt| CL[Collection Detail, dependency]
  D -->|Search| QL[Query Loading]
  QL --> Q[Query Results]
  Q -->|No results| QE[Query Empty]
  Q -->|Request fails| QX[Query Error]
  QX -->|Retry| QL
  D -->|Browse loading| DL[Browse Loading]
  DL -->|Request fails| DX[Browse Error]
  DX -->|Retry| DL
  D -->|No shelves| DE[Browse Empty]
  Q --> R[Beer Detail]
  D --> R
  P[Passport] --> R
  CL --> R
  R --> S[Saving]
  S -->|Confirmed| C[Tried Saved]
  S -->|Definitive failure or timeout| F[Save Not Confirmed]
  F -->|Check and reconcile| P
  F -->|Retry only when confirmed absent| R
  C --> P
  R -->|Read in progress| RL[Beer Loading]
  RL -->|Read success| R
  RL -->|Request fails| E[Beer Load Error]
  E -->|Retry| RL
  E -->|Back| SRC[Return to exact source frame]
  R -->|Back| SRC
  C -->|Continue| SRC
  P -->|Loading| PL[Passport Loading]
  PL -->|No records| PE[Passport Empty]
  PL -->|Request fails| PX[Passport Error]
  PX -->|Retry| PL
  TB[Persistent tabs: Home / Discover / Updates / Passport] -. present on all root frames .- H
  TB -. present on all root frames .- D
  TB -. present on all root frames .- P
  TB -. present on all root frames .- A[Updates / Notifications]
```

Use direct, low-motion transitions for navigation. Reserve one brief stamp motion for the server-success concept; duplicate it with a static state on the reduced-motion QA page. Use no sound, haptics, forced celebration, or auto-advancing screen.

## Visual application rules for the first high-fi pass

These are design rules for constructing a reviewable proposal. Exact values remain subject to CTO approval.

- Keep the chosen navy/cream heritage character, but use the stamp as the recognizable signature rather than adding passport decoration to every card.
- Use the proposed navy/cream roles for structure and readable text. The proposed gold `#D7B56D` is **not readable on cream** (about 1.74:1). Use it as a stamp fill with navy mark/label; never use gold alone to communicate a status.
- Show three distinct stamp states: `Earned` (gold fill + navy symbol/label), `Not yet` (paper fill + ink outline + text), `Locked` (muted fill + lock + a verified unlock rule). If a rule is not known, do not show a locked claim.
- The current paper canvas and card surface are too similar to create clear hierarchy by color alone. Use spacing and a visibly tested boundary/surface treatment; do not rely on a drop shadow or the very faint proposed border.
- Use a serif only for a few editorial headings or beer names; keep controls, metadata, counts, and ABV in a legible sans. Keep secondary text at least 13 px in the proposal and verify it under system text scaling.
- Design a graceful missing-art card. Do not stretch a thumbnail, invent a brewery logo, or use a generated label that could be confused with catalog art.
- Make Home and Passport visibly different: Home starts or resumes; Passport records what the person tried, liked, and earned.
- Include the four-tab recommendation in high fidelity. The three-tab concept board is illustrative and should not decide navigation by visual anchoring.
- If showing dark appearance, keep it on its separate proposal page and mark it **not approved**. Never imply the current placeholder dark theme is complete.

## Content and data worksheet

Before polishing the frames, make a small content table in `00 Read Me` with columns: `Content`, `Source`, `Verified?`, `Can appear in prototype?`, `Notes`. Include beer name, brewery, style, ABV, images, counts, badge state, collection rule, and notification. Use these rules:

1. Prefer a catalog example whose fields can be verified in the current app/repo or test fixture.
2. If data is illustrative, label the prototype or frame clearly; never present the counts/progress as actual user state.
3. If image rights/provenance are unclear, use original neutral fallback art, not a brewery label image.
4. If API behavior is unknown, show a visible dependency note outside the simulated user UI and keep the path non-committal.

## Review sequence for Codex, Muse, and the CTO

### Pass 1 — Flow and comprehension

- **Codex:** Check every prototype link, route, evidence label, API assumption, error state, and back path against the Product Truth brief and the current app branch.
- **Muse:** Critique hierarchy, naming, recovery, delight, and whether the user understands the difference between Home and Passport. Ask for the smallest three changes, not a new feature list.
- **CTO:** Review the click-through and respond in plain language: `keep`, `change`, or `not sure` for the overall path and confusing moments.

### Pass 2 — Visual direction

- **Codex:** Prepare the contrast worksheet and compare the proposed light and dark screens. Verify no gold-on-cream text, state conveyed by words/symbol as well as color, and source of each visual asset.
- **Muse:** Critique the visual proposal for premium craft, legibility, and restraint. Ask specifically whether the stamp feels earned and whether missing artwork still looks intentional.
- **CTO:** Decide whether the Heritage direction is still right, whether the four destinations remain, and how the app should behave in dark appearance. Exact palette/font choices are explicit decisions, not implied by “looks great.”

### Pass 3 — Feasibility and handoff

- **Codex:** Map each visible control to an existing screen/API or mark it `design-only/dependency`. Write acceptance criteria for success, loading, empty, error, retry, accessibility, and privacy. Check analytics only against the existing closed taxonomy.
- **Muse:** Do a final critique against the approved brief and call out implementation ambiguity.
- **CTO:** Approve the screen scope and design direction for implementation. New API/data contracts, privacy defaults, recurring costs, merge, and release remain separate CTO decisions.

## Prototype QA checklist

**Flow**

- A reviewer can start at Home and complete the Try action without explanation.
- Beer detail, error Back, and Saved Continue return to the originating surface (search, browse, Passport, or collection) and preserve context.
- Retry is available and its destination is obvious for both read and save errors.
- Passport is reachable from the save confirmation and the persistent navigation.
- Activity remains reachable without inventing a feed.

**Truth and states**

- No success stamp appears during saving or on error.
- No count, award, collection completion, friend event, or recommendation is fabricated as live behavior.
- Every loading/empty/error/success state promised in the inventory appears in the clickable map. Failed requests never masquerade as empty results.
- A stalled or ambiguous Tried save has a timeout path, does not claim success/failure prematurely, and offers state reconciliation before retry.
- Example content is labeled illustrative; asset provenance is recorded.

**Visual/accessibility**

- Earned/not-yet/locked states do not rely on color alone.
- No gold text or essential icon is placed on cream.
- Text remains readable at larger system sizes and on a narrow frame.
- Focused/selected controls remain distinguishable from decorative borders.
- Motion is brief, optional, and has a static counterpart.
- Interactive controls have at least 44 pt hit areas and descriptive labels.
- Light/dark status is explicit; unresolved dark styling is labeled as proposal.

**Review package**

- Include the shareable prototype link, a 1-page flow map, a list of assumptions, and the three questions for the CTO.
- Save Muse’s critique and Codex’s evidence review next to the design file link in the Drive decision log.
- Keep the current app PR separate: prototype approval is not a merge, production, or store-release approval.

## Ready-to-send critique prompts

**Muse flow review**

```text
Review the BeerPassport clickable prototype against the attached Product Truth and Core Flows and Clickable Prototype Build Packet. Focus on first-use comprehension, Home versus Passport role clarity, search-to-Tried path, save confirmation, and preserving context after beer-load failure. Identify the three biggest blockers with exact frame names and smallest fixes. Treat the four tabs as a recommendation, not approved fact. Do not invent APIs, data, social activity, or features, and do not edit app source.
```

**Codex source/feasibility review**

```text
Compare every interactive element and data claim in the BeerPassport clickable prototype with the current mobile branch, its API docs, analytics taxonomy, and project-hub records. Do not edit app files. Return a table with frame/control, evidence, status (existing / design-only / dependency / unknown), exact behavior constraint, and acceptance check. Call out any sample content that could be mistaken for real user or catalog data.
```

## Decision log for the next review

Bring these together in one review instead of asking for a series of small approvals:

1. Does the Home → Discover → Beer detail → Tried confirmation → Passport flow feel right?
2. Keep the four primary destinations and approve the proposed **Updates** label for the existing notification route?
3. Approve the paired light/dark Heritage token proposal and system appearance behavior?
4. Is the Heritage stamp treatment strong enough while remaining calm and readable?

Codex’s starting recommendation is **yes to the core flow, keep the four destinations, design a matching dark proposal before the final visual gate, and keep stamp celebration brief**. Exact screen visuals, API additions, privacy choices, and production decisions remain subject to CTO approval.
