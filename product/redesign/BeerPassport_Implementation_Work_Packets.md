# BeerPassport Redesign — Implementation Work Packets

**Status:** Agent-ready execution plan; product gates remain with the CTO  
**Prepared:** December 7, 2026  
**Scope:** Mobile app follow-on work after the Heritage Passport direction and clickable prototype packet. No source changes are authorized by this document.

## Product direction to implement

Use the selected Heritage Passport direction: warm paper-like surfaces, deep navy structure, restrained brass/gold ornament, editorial typography, confident whitespace, and small purposeful motion. Keep the interface modern and quick to scan. Gold is decorative on light backgrounds; pair earned gold surfaces with dark labels. Continue to respect dynamic type, screen readers, reduced motion, dark appearance, and minimum 44 pt touch targets. The currently proposed palette is a design starting point; dark-mode values are placeholders and need their own approved design pass.

The user loop is **find a beer → understand it → mark it tried → see it kept in the Passport → choose what to explore next**. Home starts or resumes; Discover helps find; Beer Detail makes a confident decision and logs; Passport preserves history. Activity retains current notification behavior until a real social-feed contract exists.

## Codex recommended design defaults for CTO review

These defaults reduce design burden while keeping product decisions reviewable. They are recommendations, not silently approved product decisions.

| Decision | Recommended default | Why |
|---|---|---|
| Primary navigation | Keep the four destinations and order from merged PR #63, with the proposed UI label **Updates** for the notification destination: Home / Discover / Updates / Passport. Keep collections inside Passport and Discover. | “Updates” suits notifications and friend requests without implying that a social feed already exists. The internal route can remain `Activity` if changing it would add unnecessary code churn. |
| Appearance | Support both light and dark appearance and follow the device setting, matching current app behavior. Replace placeholder dark tokens as part of this redesign. | Avoids degrading the interface for users whose device is already in dark mode. |
| Passport | Open on Tried; use a nearby Tried / Favorites switch. Defer Want-to-Try until its data contract is agreed. | Preserves PR #63 behavior and keeps separate intentions separate. |
| Activity | Keep notifications and friend/profile entry. Do not make a friend log feed the default Home or Activity content yet. | Current privacy and feed API evidence do not support that promise. |
| Typography | Fraunces Semibold for a few large editorial titles; platform system sans for body, metadata, counts, and controls. Bundle the font locally if selected; retain its license file. | Adds a crafted editorial note without a runtime font request or paid service. Google Fonts distributes Fraunces under OFL. |
| Motion | Use one short stamp appearance after a server-confirmed Tried save; render the final static stamp when reduced motion is enabled. No streak pressure, leaderboard, forced animation, or auto-advance. | Makes success feel kept and earned while preserving calm and reduced-motion support. |

### Proposed semantic color tokens

The light proposal retains the concept-board colors. The Heritage Night values below are a Codex starting proposal because the current app follows system appearance but its dark palette is unfinished. Ratios are foreground/background checks using WCAG relative luminance; verify them again in the design file and on device before approval.

| Role | Heritage Day | Heritage Night | Example text / UI contrast |
|---|---|---|---|
| Canvas | `#F7F1E5` | `#101820` | — |
| Surface | `#FFFCF5` | `#19252F` | — |
| Brand header surface | `#102B45` | `#567086` | Day cream on navy: 12.84:1; Night paper text on slate-navy: 4.59:1; Night panel vs canvas: 3.46:1 and vs surface: 3.01:1 |
| Brand ink / earned-stamp label | `#102B45` | `#102B45` | On earned gold fill: Day 7.38:1; Night 8.04:1. Do not use this dark navy as Night body text on dark surfaces. |
| Primary text | `#1C2732` | `#F5F1E8` | Night on canvas: 15.87:1; on surface: 13.83:1 |
| Supporting text | `#586572` | `#C0C7C8` | Day on canvas: 5.30:1; Night on canvas: 10.43:1 and surface: 9.09:1 |
| Earned stamp fill | `#D7B56D` | `#E0BD72` | Navy label on fill: Day 7.38:1; Night 8.04:1 |
| Error | `#A6313B` | `#FF9C9C` | Day on canvas: 5.98:1; Night on canvas: 8.94:1 |
| Success | `#28634C` | `#82C6A2` | Day on canvas: 6.27:1; Night on canvas: 8.99:1 |
| Card boundary | `#93846C` | `#65717A` | Day on canvas: 3.24:1; Night on surface: 3.12:1 |

Gold is reserved for earned decoration; do not use it for ordinary text, default actions, or neutral focus states. Use a visible 3:1 boundary only where a boundary communicates a control or card edge, and use spacing and surface tone for the rest. Keep the stamp state explicit in text and shape (`Earned`, `Not yet`, `Locked`), never by color alone. Fraunces is available in [Google Fonts' source repository](https://github.com/google/fonts/tree/main/ofl/fraunces); confirm and retain the bundled font's OFL notice if packaged.

**Muse review incorporated:** the first Night proposal reused the Day navy header on near-black Night surfaces, where the header boundary had only about 1.1–1.2:1 contrast. The new `#567086` header-surface proposal is intentionally a separate semantic color with its own text color; the calculated pairs are listed above. Muse also recommended clarifying the notification-tab label; Codex recommends **Updates** pending CTO review.

## Current foundation

Merged [PR #63](https://github.com/FrankPizz10/beer-passport/pull/63), from `feature/product-redesign-home-discover` into `release/2.0`, is the implementation baseline (merge commit `4612e50d4d2e512a2970e8c061f83dc479cedbe6`). It reworks Home, Discover/search, and Passport; uses typed, paginated V2 discovery search/browse; introduces the four-destination Home/Discover/Activity/Passport navigation; and accepts nullable beer detail fields returned by the current backend. Its PR description leaves the alternate palette and broader features as proposals. The CTO retains product decisions and future merges.

Known repository/API constraints from `beer-passport/docs/api-and-data.md` and `docs/analytics.md`:

- Tried/Liked writes go through the existing userbeer upsert. The sent `collection_id` is currently ignored by the server, so do not claim a beer was logged toward a particular collection.
- Existing analytics has a closed event/parameter taxonomy. `beer_logged` currently sends `source: "beer_screen"`; any additional source or event requires updating and reviewing the taxonomy and docs. Never send beer names, IDs, queries, or user content.
- A private-account friend request may return HTTP 202 and a pending request row. The legacy client currently discards this distinction.
- No confirmed Want-to-Try persistence contract, private tasting-note field, or distinct friend activity-feed endpoint is in the audited mobile API inventory.
- Collection award and qualifying-beer semantics must be server-confirmed; do not infer completion from local counts.

Additional product constraints from the project hub's `PROJECT_CONTEXT.md` and `research/image-licensing.md`:

- The intended loop rewards exploration and collection progress, then returns people to discovery; preserve that emotional arc without cloning check-in feeds or adding pressure mechanics.
- Tried, Liked, and Want-to-Try are three distinct intentions. A future Want-to-Try feature must not inflate Tried counts or collection progress.
- Badge awards must be idempotent and collection rules data-driven on the backend.
- Every product image, logo, and profile image needs documented permission. Prefer manufacturer-approved assets or original category illustration; never scrape another beer app's data/images or rely on a paid catalog/image feed in the lean baseline.
- The original target is approximately $0–15/month excluding app-store fees and optional services, but this is a planning target, not a current verified quote. Measure current spend before promising a budget.
- The project hub's December 6 system snapshot describes production as a single Lightsail host and flags Google Cloud/Firebase billing as reportedly past due, not independently verified. Before designing a feature that relies on Firebase or another metered service, have the CTO verify the account's billing and current monthly costs. Do not assume the historical target equals today's spend. See [System Overview](https://github.com/FrankPizz10/beer-passport-project/blob/main/SYSTEM_OVERVIEW.md).
- Measure first-log activation, week-one return, logs per active user, collection progress, friend interactions, reliability, and actual recurring cost before expanding the roadmap.

## Execution rules for Codex and Muse

1. Keep work in small feature branches and pull requests. Never push to `main`, force push, or merge. The CTO makes merge and product decisions.
2. Before coding a packet, Muse returns a short file/API map, proposed user states, and a cost/dependency check. Codex reviews the plan against the repo docs and the prototype packet.
3. Implement one packet per PR unless a purely visual adjustment is a direct continuation of its owning PR. Include empty, loading, error, retry, success, and offline behavior where relevant.
4. Use existing API clients, TanStack Query conventions, image handling, and local assets. Do not add a paid API, runtime image generation, analytics vendor, or backend service without a demonstrated requirement and CTO approval.
5. At each product gate, show screens and flow evidence, list unresolved API assumptions, and ask the CTO only for decisions the evidence cannot settle.
6. Do not add verification commands beyond repository policy. When checks are authorized/requested, report precisely what ran and any platform limitation.

## Recommended PR sequence

### Packet 0 — Close the design gate and reconcile the foundation

**Owner:** Codex with Muse critique; CTO decides. **Output:** approved visual/nav/state spec before broad implementation.

- Review PR #63 against the Heritage storyboard and `BeerPassport_Clickable_Prototype_Build_Packet.md`.
- Resolve the four product choices in the final section below; reconcile the prototype’s navigation labels and light/dark behavior with the existing branch.
- Check all four tabs, deep links, source-aware return routes, and dynamic type in the prototype. Do not invent backend data for a polished demo.
- Capture a small approved token sheet and reusable component inventory (paper/surface, ink, brass, type scale, card, button, tab, stamp, skeleton, empty/error state).
- Run a quick usability review of the clickable prototype with five people who enjoy trying or collecting beverages. Give them only three tasks: find a beer, record it Tried, and find it again in Passport. Observe where they pause; Muse revises the flow and Codex checks that the revised labels/data still match the API. If recruiting is unavailable, do a heuristic walk-through with the same three tasks and label it internal review, not user validation.

**Exit:** one CTO-approved direction and a source-aware screen/state map. PR #63 is merged; future implementation proceeds in a new feature branch after the design gate.

### Packet 1 — Make the core loop reliable and delightful

**Priority:** P1. **Owner:** Muse implementation; Codex review. **Backend:** none expected.

- Refine Home, Discover, and Passport to the approved Heritage visual spec while retaining PR #63’s real data and pagination behavior.
- Ensure Home is a launch/resume page rather than a second Passport. Show one verified next step and a clear Discover entry.
- From Discover, open Beer Detail; log Tried using the existing write; return to the originating query/shelf/Passport/collection context. Keep the source route through back, retry, and successful save.
- Show “saved” only after server confirmation. For timeout/uncertain mutation outcomes, say the result could not be confirmed, reconcile with the server-backed Passport state, and avoid an unsafe duplicate action.
- Preserve search query and scroll position when practical. Include no-result, initial loading, pagination, refresh, offline, and recoverable error states.
- Keep current analytics taxonomy and privacy limits. Do not create “quick log from card” unless it uses the same validated server mutation and source tracking has been reviewed.

**Acceptance:** A first-time user can find a catalog beer, inspect it, mark it Tried once, see confirmation, and find it in Passport. A returning user can resume discovery without losing source context. Screen readers announce action/result; controls meet 44 pt minimum; motion respects reduced-motion settings.

### Packet 2 — Passport craft and trustworthy collection progress

**Priority:** P1. **Dependency:** verify backend fields and award rules before UI states.

- Make Tried and Favorites feel like curated passport pages, with clear counts, date/metadata only when returned, and designed image fallbacks.
- Add collection cards only from real collection/progress data. Explain the qualifying rule and distinguish in-progress from server-awarded.
- Verify whether award status is durable and whether a beer qualifies before building stamps or completion states. Do not imply `collection_id` attribution from the current Try/Like POST.
- Make empty, loading, partial failure, and retry states explicit; failure to load awards must not look like “no awards.”

**Acceptance:** every count/progress claim maps to a response field; earned decoration appears only for a server-confirmed award; a partial endpoint failure does not erase otherwise available Passport content.

**Enjoyment check:** progress should feel like a keepsake and an invitation to explore, not a score or obligation. No streak-loss copy, public ranking, or red “behind” treatment.

### Packet 3 — Activity and friend-request continuity

**Priority:** P1 continuity, limited scope. **Dependency:** confirm existing notification and friendship response contracts.

- Preserve notification list, unread count, profile, and friend-list routes in the new navigation.
- Model friend-request outcomes separately: accepted friendship vs pending request (HTTP 202). Provide status and next action without claiming the request was accepted.
- Make loading, empty, permission/privacy, and error states clear; honor visibility settings.
- Do not create a beer activity feed or imply friends’ Tried events are public.

**Acceptance:** the user can reach current notifications and friend/profile flows; pending requests remain visibly pending; private data does not leak into Home or Passport.

### Packet 4 — Optional tasting memory

**Priority:** P2; can be prototyped visually, but release depends on a data contract.

- First validate whether existing APIs persist dates/notes and whether those fields are private. If not, write a minimal backend proposal (data shape, ownership, deletion/export behavior, privacy default) before mobile implementation.
- Keep note optional, short, and private by default. Do not add star ratings, public reviews, or a social composer in this packet.
- If no contract is approved, ship only the currently supported Tried/Liked action and leave notes out of the release UI.

**Acceptance:** a note is never displayed as saved unless persisted; visibility is clear at entry and read time; cancellation and write failure retain the draft safely without duplicate logs.

### Packet 5 — Want-to-Try, only after validating retention value and API

**Priority:** P2. **Dependency:** CTO prioritization plus backend/API contract.

- Define the distinction from Tried, persistence, duplicate handling, deletion, offline behavior, and account migration.
- Prototype placement in Discover and Passport with Muse before coding; keep it secondary to Tried.
- Avoid adding another server/data vendor. Reuse the project backend and current query/mutation stack if feasible.

**Acceptance:** a saved item remains distinct from a Tried beer in counts, collection progress, and Passport; retries are idempotent; the user can remove it.

### Packet 6 — Shareable Passport and future discovery

**Priority:** P3 after core loop and privacy/deep-link review.

- Start with a locally rendered share card using already available data, only after share visibility and attribution rules are clear.
- Keep friend activity feed, barcode lookup, nearby venues, and recommendations out of the first redesign. Each needs its own evidence, API/data owner, privacy review, and cost estimate.
- Prefer existing catalog and local assets. No paid barcode, venue, or recommendation API in the lean baseline.

## Lean software and working setup

Use what the team already has wherever possible:

- **Design/prototype:** Penpot is the cost-first default for shared flows and a clickable prototype. Use Figma Starter if its review/editor experience is already familiar; its free shared-file page limits currently require a compact file structure. Otherwise keep the current storyboard + build packet as the review artifact and prototype in the existing React Native app after Packet 0. Do not buy a seat just to reproduce static screens.
- **Implementation:** existing GitHub repo and pull requests; React Native/Expo, TypeScript, existing API/query stack, and the current local editor/Codex + Muse workflow.
- **Assets:** custom vector/SVG or React Native vector components for passport marks, local optimized catalog assets when licensed; use typography and layout fallbacks instead of paid image sourcing or runtime generation.
- **Planning/approval:** existing Google Drive docs for the product plan, truth/core-flow contract, agentic playbook, clickable build packet, and this work packet. CTO approves the visual gate in those docs before the UI implementation packet proceeds.
- **Quality:** existing lint/typecheck/format scripts when authorized. Manual iOS and Android checks at key milestones; no new paid testing service needed for the first slice.

**Cost baseline:** no required new software spend. Before adding a service dependency, verify current Lightsail/Firebase bills, quotas, and team subscriptions; avoid new analytics, image, map, barcode, chat, or feed vendors until a measured need appears. The reported Firebase billing issue is not verified in the hub, so confirm the account state rather than assuming either an outage or a healthy free tier.

Penpot stays the default because the design task needs a small shared prototype, not paid seats or a mature design-system platform. If the existing team chooses Figma Starter, keep its current shared-file page limit in mind; if that blocks collaboration, stay with the uploaded storyboard/build packet and implement the prototype in the app rather than buying seats for this phase. [Penpot plans](https://penpot.app/pricing) · [Figma plans](https://www.figma.com/pricing/) · [Starter plan overview](https://help.figma.com/hc/en-us/articles/13838684089751-Starter-plan-overview)

## Design gate for the CTO

The storyboard establishes the Heritage Passport direction. Codex recommends approving the defaults above as one package or asking for a specific change. The remaining product gate is to review the light/dark palette in actual prototype frames and confirm the four-route navigation and the **Updates** label:

1. Approve or adjust the proposed day/night tokens and type pairing after viewing them in the actual Home, Discover, detail, and Passport screens.
2. Confirm whether the current four destinations remain the launch navigation.

Keep changes to spacing, icon weight, and decorative details within the approved design system; Muse can resolve those during the prototype pass and bring back only tradeoffs that affect comprehension, accessibility, or implementation cost.

## Source documents

- [Product Redesign and Feature Plan](https://docs.google.com/document/d/164EpsB2WdSIDvzgazw5Iev_WasP2qdlb/edit)
- [Product Truth and Core Flows](https://docs.google.com/document/d/1xBoj88R87cQezZQXDY7u_ViFn7mhUouT/edit)
- [Design and Agentic Workflow Playbook](https://docs.google.com/document/d/1nwltm9aiSPS-1RbIBdRHFQ-TtGmtTIZ7/edit)
- [Clickable Prototype Build Packet](https://docs.google.com/document/d/1CT_pdCfKam52ICE2WjGi_Gb85Ex3oRwK/edit)
- [PR #63 — Home, Discover, and Passport (merged)](https://github.com/FrankPizz10/beer-passport/pull/63)
- [BeerPassport project context](https://github.com/FrankPizz10/beer-passport-project/blob/main/PROJECT_CONTEXT.md)
- [Image and catalog data licensing research](https://github.com/FrankPizz10/beer-passport-project/blob/main/research/image-licensing.md)
- [Project roadmap](https://github.com/FrankPizz10/beer-passport-project/blob/main/ROADMAP.md)
