# BeerPassport 2.0 Product Redesign and Feature Plan

> **Authority update (2026-12-23):** This remains historical product context and useful journey material. Exact navigation and the active implementation sequence are no longer proposals: DEC-006/007 and the [authoritative Heritage 2.0 plan](Heritage_2.0_Implementation_Plan.md) govern. Superseded stage/status text below must not be treated as active backlog.

**Status:** Product proposal for CTO review  
**Prepared:** December 6, 2026  
**Scope:** Mobile experience and feature sequence. This advances the V2 foundation; it does not replace the platform or authorize production changes.

## Product promise

BeerPassport helps people remember what they have tried, find the next drink they will love, and make a personal collection out of exploring. Every core action should feel quick, warm, and worth keeping.

The app should feel like a beautifully kept travel passport: editorial, tactile, celebratory, and easy to use one-handed. Discovery and personal progress lead. Social activity adds encouragement without turning the product into a noisy feed or drinking competition.

## Product principles

1. **A satisfying first minute.** A new user can find a beer, mark it tried, and see it appear in their passport without a tutorial.
2. **Fast, forgiving capture.** Logging is a short action; notes, likes, and sharing are optional.
3. **Progress with meaning.** Collections explain what counts, show the next useful step, and celebrate completion without streak pressure.
4. **Personal by default.** A tasting note is private unless the user chooses to share it. Profile and activity visibility follow explicit settings.
5. **Every catalog entry looks intentional.** Use approved product photography when available, original style artwork next, and refined typography as the final fallback.
6. **Premium craft, lean operations.** Invest in typography, layout, motion, iconography, and reusable illustrations. Avoid paid data APIs, generated images at runtime, and infrastructure before validated need.

## Feature priorities

| Priority | Feature | User value | Scope and dependency |
|---|---|---|---|
| P1 — Relaunch core | Discover and search | Find a beer by name, brewery, or style; useful filters and clear results | Existing catalog/search API; retain server pagination and relevance |
| P1 — Relaunch core | One-tap Tried logging | Record a tasting from results or detail; optional private note and Liked state | Preserve existing Tried/Liked contracts; review API before adding fields |
| P1 — Relaunch core | Personal Passport | Visual history, tried count, liked picks, current collection progress | Reuse existing history and collection data |
| P1 — Relaunch core | Collection journeys and badges | Understand the goal, progress, and reward; celebrate completion | Data-driven definitions and server-confirmed, idempotent awards |
| P1 — Relaunch core | Activity and existing friend/profile continuity | Keep notifications, friend list and public profile routes easy to reach | Existing routes are legacy; verify privacy behavior. Private friend requests can return 202 and the current legacy client loses the pending state (D6). Do not label this an activity feed. |
| P1 — Relaunch core | Empty, loading, offline, and error states | Know what to do and recover without losing context | Use existing query, network, and error foundations |
| P2 — Retention | Want-to-Try list | Save interesting beers for later | Distinct intent from Tried; agree API/data model first |
| P2 — Retention | Lightweight tasting memory | Optional short note, date, and Liked signal | Private by default; avoid complex rating taxonomies |
| P2 — Retention | Shareable passport/collection cards | Share a milestone as an image or link | After deep-link and privacy contracts are stable |
| P2 — Validate dependency | Opt-in friend activity feed | See friends’ shared beer logs and earned milestones | No distinct feed endpoint found in the audited mobile API inventory; define event and privacy contract before designing as a real-time feed |
| P3 — Validate first | Barcode lookup, nearby venues, recommendations, chat, streaks, public leaderboards | Potential convenience or discovery value | Defer until catalog coverage, retention evidence, and cost justify complexity |

**Recommendation:** ship the P1 loop before barcode lookup, venue data, recommendations, chat, or streak mechanics. These add data, service, or moderation dependencies without fixing first-use friction.

## Navigation and information architecture

Use four primary destinations with a persistent, thumb-friendly bottom bar:

- **Home:** a short welcome, one clear Discover action, and at most one verified continue prompt. Its job is to help someone start or resume; it is not a duplicate Passport dashboard. Do not promise ranked recommendations or a friend feed in Home.
- **Discover:** unified search with quick filters for style/type and brewery; make search mode visible and easy to change.
- **Passport:** the durable personal record—Tried history, liked picks, active collections, and earned badges. Want-to-Try remains P2.
- **Updates (existing Activity/Notifications route):** preserve notification destination/count behavior. The recommended visible label is Updates while no feed exists. Expose friend list/profile routes from a clear action when current privacy and request states are handled.

This four-route model (Home, Discover, Activity, Passport) is the current PR #63 implementation and the cost/continuity recommendation, not final CTO-approved navigation. The design recommendation is to label the existing Activity/Notifications destination **Updates** in the UI while keeping its route and behavior. Keep profile/settings accessible from a stable header action. Keep Collections reachable from Discover and Passport until evidence supports a separate tab. Use a modal or bottom sheet for quick logging only if it preserves the existing detail-screen logging path and does not require a new API contract.

## Core user flows

### First session: find, log, understand

1. Sign up/sign in, then land on a short welcome screen with one promise and one action: Find a beer.
2. Search by name, brewery, or style. Show recent searches and useful starter categories when empty.
3. Open a detail screen with style, brewery, ABV when present, and approved artwork/fallback. Keep Mark tried visible.
4. Confirm the server-saved Tried state with brief feedback. Offer the existing optional Like action without blocking completion. Private notes are a later dependency, not in the current API inventory.
5. Show a confirmation panel with the new passport entry and any collection progress changed. One tap returns to search.
6. Home offers a next step backed by current data: continue a verified collection, discover through an existing browse shelf, or open Updates. Do not invent “related” recommendations.

### Returning session: resume progress

1. Home prioritizes a verified unfinished collection or a direct Discover action. Want-to-Try and friend activity feed remain future dependencies.
2. A collection screen explains only server-confirmed rules/progress and links to its beers. Confirm the qualifying-item and progress contracts before designing a “next missing beer” feature.
3. If the server returns a durable earned badge, show a compact celebration. Do not infer completion from local counts or award a badge on the client.

### Activity and friend continuity: preserve current behavior

1. Keep the existing Activity/Notifications route reachable while tabs are redesigned.
2. Keep friend list/profile routes accessible, but do not create a feed or imply all friend logs are shared.
3. Friend-request outcomes must distinguish accepted friendship from a pending private-account request (the server can return HTTP 202); verify the client behavior before polishing this flow.
4. Any future feed needs explicit opt-in/visibility, event payload, ordering and privacy validation first.

## Screen and interaction design

- **Home:** restrained editorial greeting, one prominent Discover action, and at most one verified resume card. It has a different job from Passport; avoid duplicating history, collections, and award lists here. Avoid an infinite feed as the default.
- **Search results:** readable cards with name, style, brewery, optional ABV, and artwork. The no-image case must still look designed.
- **Beer detail:** hierarchy is name, style/brewery, useful attributes, optional description, then one dominant Tried action. Do not require a star rating.
- **Quick log:** bottom sheet with immediate save; optional like and short private note; explicit share control only if sharing is available.
- **Passport:** the permanent personal record: count and personal highlights first, then Tried/Favorites history, collections, and earned badges. Keep progress easy to browse.
- **Collection detail:** plain-language completion rule, progress with a text equivalent, earned/locked state, and a Find what’s next link.
- **Activity:** preserve existing notifications and friend/profile navigation; do not redesign it as a feed until API/privacy support is verified. No autoplay or public leaderboard.
- **Feedback:** loading skeletons, contextual retry, and empty states with one useful action. Respect reduced motion and screen readers.

## Visual direction

**Selected direction: Heritage Passport, with modern minimal restraint.** The CTO selected this direction on December 7, 2026, and approved continuing with the focused Home → Discover → Beer detail → Recovery → Passport saved concept. The signature is the personal passport record and its earned stamps; keep the layout contemporary, clear, and quick to use.

The following are design roles to explore, not final implementation tokens:

- Warm cream/paper for the primary canvas and dark ink/navy for high-contrast structure.
- Restrained muted gold only for earned stamps, badges, or completion moments; never use a reward color as routine decoration.
- Gold on cream does not meet text contrast. Use gold as a filled stamp with navy label/icon and an explicit “Earned” label; use distinct outlined/labeled “Not yet” and locked states. Never signal state by color alone.
- Expressive serif for a limited set of editorial titles; clean, legible sans serif for controls, metadata, and long copy.
- Generous spacing, subtle borders, low elevation, and original line/vector illustrations. Avoid distressed textures, glossy gradients, heavy shadows, tiny all-caps labels, and dense dashboard grids.
- Functional error/success colors must remain distinct from the decorative/reward palette and meet contrast needs.
- Original vector style illustrations can cover catalog entries with no approved image. Do not source product imagery without a documented permission basis.
- Motion is short and purposeful: a stamp/check on confirmed logging, progress refresh, and restrained badge reveal. Honor reduced motion.

Exact colors, typefaces, tab order, and screen layouts still need a design review. The app currently follows device appearance, but dark-theme tokens are placeholders. The design packet must include light and dark appearance behavior before visual approval; present a dark Heritage variant as a proposal, then ask the CTO to choose whether to support it in the first slice. See the [Design and Agentic Workflow Playbook](https://docs.google.com/document/d/1nwltm9aiSPS-1RbIBdRHFQ-TtGmtTIZ7/edit) and [Product Truth and Core Flows brief](https://docs.google.com/document/d/1xBoj88R87cQezZQXDY7u_ViFn7mhUouT/edit), plus the [three-direction concept board](https://drive.google.com/file/d/1fw3yG04gymrohpS3WlV0QP7wEWTvLRVe/view?usp=drivesdk) and [focused Heritage flow storyboard](https://drive.google.com/file/d/1LMPvs_MWHFYLbQYUfuNorH8K8gdLx0Ig/view?usp=drivesdk).

Implement through the existing typed theme tokens and shared Button, AppText, and Card primitives. Validate contrast, dynamic text sizing, touch targets, and VoiceOver/TalkBack labels as screens migrate. Existing light-only token values are a foundation, not a completed visual design or a dark-mode commitment. Make Home’s resume action and Passport’s permanent-history role visibly distinct in wireframes.

## Build plan

### Stage 0 — Product and interface validation

- Review current screens, API contracts, and data model in the app’s release/2.0 line.
- Map P1 flows to existing screens/endpoints; record gaps before payload changes.
- Produce low-fidelity flows and a clickable prototype for Home, Discover, beer detail/recovery, Passport, collection detail, and existing Activity/Notifications access (proposed label: Updates). Prototype a friend feed only as a clearly labeled future concept until its endpoint/privacy contract is verified.
- Review the prototype with the CTO before treating palette, navigation, or new fields as approved.
- Use Penpot as the cost-first prototype option or Figma Starter if its editor/review experience works better. No paid design software is required to start.

### Stage 1 — Discover and log

- Redesign Home and Discover around search, useful empty states, and quick logging.
- Add detail and one-tap Tried flow through the typed API/query layer.
- Preserve request/response shapes unless a reviewed API contract change is needed.
- Capture funnel events without query text, tasting notes, friend names, or personal content.

### Stage 2 — Passport and collections

- Redesign Passport, collection progress, badges, and completion feedback.
- Keep awards server-confirmed; use optimistic progress only when rollback is clear.
- Preserve historic achievements if collection definitions change.

### Stage 3 — Friends and finish

- Preserve existing Notifications, friend list, and profile access in the new visual system.
- Verify private-profile/request behavior before changing the friend flow. Do not ship a feed until its endpoint and visibility contract are verified.
- Add Want-to-Try after the API/model contract is agreed. Revisit share cards after deep links are verified.

### Stage 4 — Controlled release

- Verify new and returning journeys with synthetic/staging accounts on iOS and Android.
- Release to a small test group and watch activation, week-one return, log completion, search success, error rate, and spend.
- Use observed behavior to choose P2 work. This plan alone does not authorize production flags, OTA publishes, or store submissions.

## Software and service needs

| Need | Recommendation | Cost posture |
|---|---|---|
| Mobile | Existing React Native + Expo, React Navigation, TypeScript | Keep; no rewrite |
| API/data | Existing Express/TypeScript + Prisma + PostgreSQL path | Keep architecture and contracts |
| Server state | Existing TanStack Query | Keep; avoid another global state library |
| Identity | Existing Firebase Authentication | Keep; no auth migration |
| Crash monitoring | Existing Sentry | Conservative sampling; verify actual billing/coverage |
| Product events | Existing Firebase Analytics | Small event schema; minimize personal data |
| Notifications | Existing Expo Notifications | Meaningful, user-requested events only; defer campaigns |
| Design/prototype | Figma free tier if available; otherwise local wireframes | No paid subscription needed to start |
| Imagery | Original vector fallback plus explicitly approved catalog imagery | No per-image runtime service or unlicensed bulk source |
| Barcode, venue, AI, recommendations APIs | None in P1 | No new paid API before validated case and cost cap |

**Cost rule:** first inspect actual recurring bills and service quotas. The October 2026 relaunch plan named roughly **$0–$15/month** as an initial infrastructure target at low usage, excluding store fees and optional paid services; this is a historical planning target, not a current quote. The project hub's December 6 snapshot reports production on one Lightsail host and notes Firebase/Google Cloud billing was reported past due but not independently verified. Confirm actual account status and spend before adding a feature that depends on a metered service. Keep product work in the existing stack. Set a monthly alert before adopting paid services, and configure provider budgets/hard limits where available; alerts alone do not cap spend. See the [System Overview](https://github.com/FrankPizz10/beer-passport-project/blob/main/SYSTEM_OVERVIEW.md).

## Measurement

Use the existing closed analytics taxonomy as the starting point; do not invent event names or parameters in this plan. The current app taxonomy includes `screen_view` (automatic), `search_performed` (no parameters), `beer_logged` / `beer_unlogged` with a closed source enum, and other established events. For the relaunch funnel:

- Use the automatic `screen_view` allowlist for screen transitions.
- Use `search_performed` as currently defined (it takes no parameters); do not send query text or result contents.
- Use server-confirmed `beer_logged` / `beer_unlogged` only at an allowed source. The current taxonomy says `beer_screen` is the only live source; adding a new source requires the taxonomy and analytics documentation to change first.
- Collection progress/completion or feed-open events require a reviewed taxonomy change; they are not existing P1 events.

Primary outcomes: first-session first-log completion, search-to-log conversion, successful log time/steps, week-one return, collection progress (from server data), and crash-free sessions. Establish a baseline before numeric targets. Never log notes, precise location, contacts, friend names, query text, or private profile content. See the mobile `docs/analytics.md` closed schema before proposing additional events.

## Definition of ready and done

**Before implementation:** each screen has an agreed flow and visual direction; current contracts/behavior are mapped; new data needs are reviewed; CTO selects the prototype direction.

**For each increment:** acceptance covers normal, loading, empty, error, offline, accessibility, privacy, and recovery states; UI uses shared theme primitives; API changes are backward-compatible or have a cross-repo contract; assets have approved provenance; checks and screenshots/evidence follow mobile repo rules.

**Relaunch exit:** a new user can search, log, and understand progress without help; existing history/account access remains; friend activity respects visibility; iOS and Android flows are verified; analytics contain no tasting content/PII; cost is checked against baseline.

## Muse / Codex execution brief

Codex owns the product brief, sequence, cross-repo API contracts, and review packet. Muse should take bounded, feature-sized implementation briefs in the mobile repository after prototype direction is selected. Start with Discover → detail → Tried, using mocked/staging data when backend work is not ready. Give API changes an explicit owner and contract note. Request independent QA/review before CTO review. The CTO retains merge, production, store, and material-cost decisions.

For the concrete PR sequence, acceptance criteria, API gates, and cost-first software setup, use the [Implementation Work Packets](https://docs.google.com/document/d/1Etgmlv0-fXGjHea94oJ4RQc_0C59dMpU/edit) alongside the [Clickable Prototype Build Packet](https://docs.google.com/document/d/1CT_pdCfKam52ICE2WjGi_Gb85Ex3oRwK/edit).

## Source notes

- [BeerPassport 2.0 Product and Engineering Plan (Google Drive)](https://docs.google.com/document/d/1NYyXpmquDjGi_xyrRfzpATud4IrrJTe3/edit)
- [BeerPassport 2.0 Agentic Development Transformation (Google Drive)](https://docs.google.com/document/d/1cIrqkEXjtte7Lo2z8wSVTuLV5UzcMboYSLXUIpEGigM/edit)
- [Project hub: CURRENT_STATE.md](https://github.com/FrankPizz10/beer-passport-project/blob/main/CURRENT_STATE.md)
- [Project hub: ROADMAP.md](https://github.com/FrankPizz10/beer-passport-project/blob/main/ROADMAP.md)
- [Mobile V2 README](https://github.com/FrankPizz10/beer-passport/blob/release/2.0/README.md)
- [Mobile P0 implementation plan (Google Drive)](https://docs.google.com/document/d/1MB5V9vLJDrIQfydM7ZxazE1v3FcpQr9X/edit)

Historical proposal status at writing: the Heritage Passport visual direction and primary-flow concept had approval to continue refining. Exact tokens still need calibration; navigation is now approved in DEC-006, artwork scope in DEC-007, and production release remains separately gated.

## Implementation update — December 7, 2026

The first mobile slice landed in [PR #63](https://github.com/FrankPizz10/beer-passport/pull/63), merged to `release/2.0` on 2026-12-07: redesigned Home, server-ranked paginated Discover with browse shelves, and the Tried/Favorites Passport view. It preserves the existing theme tokens and beer detail logging flow.

An independent product review supported keeping beer detail as the reliable Tried path, retaining direct access to profile/activity, and avoiding paid services in this increment. Formatting, TypeScript, and ESLint checks pass.

The CTO selected the Heritage Passport direction and responded positively to a focused five-screen concept. Since the first version of this update, the follow-on slices have also merged to `release/2.0`:

- [PR #64](https://github.com/FrankPizz10/beer-passport/pull/64): the approved Heritage Day and Night theme applied in code, so the palette/type gate and the dark-appearance question are decided for this pass (both appearances are designed, not placeholder).
- [PR #65](https://github.com/FrankPizz10/beer-passport/pull/65): Heritage styling for the Updates (notifications) screen. The four primary destinations are Home, Discover, Updates, Passport.
- [PR #68](https://github.com/FrankPizz10/beer-passport/pull/68): Passport loading and error states.
- [PR #70](https://github.com/FrankPizz10/beer-passport/pull/70): collection loading and error states.
- [PR #69](https://github.com/FrankPizz10/beer-passport/pull/69): Tried saves are confirmed successful before the saved state is shown.
- [PRs #61, #66, #67](https://github.com/FrankPizz10/beer-passport/pull/61): local iPhone simulator development with seeded auth/data, so the redesigned journeys can be exercised locally.

Stage status against the build plan above: Stage 0 is complete in substance. The clickable prototype exists in two forms: the Figma file "BeerPassport — Heritage Prototype" (inventoried December 7, 2026 via the CTO's Chrome browser: a grayscale clickable-flow page with the Build Packet's 14 core frames plus 17 saved-state and retry-recovery variants and working prototype links, an editable-components page, and a Heritage Day + Night proposals page whose in-file palette is labeled provisional), and the in-code redesign branch merged as PR #63. Per the CTO's December 7, 2026 rule, agents read Figma through Chrome and write through the MCP connector, because Starter caps MCP reads at 20 per month (writes exempt). Stage 1 is complete except quick-log refinements. Stage 2 is partially complete: Passport and collection states are in, but collection journeys, progress, badges, and completion feedback still need feasibility review and follow-up implementation. Stage 3 is not started beyond the Updates restyle: friend-flow privacy verification is outstanding and Want-to-Try waits on an API/model contract decision. Stage 4 (controlled release) is not started; EAS remains unrestored and the only open mobile PR is [#58](https://github.com/FrankPizz10/beer-passport/pull/58) (EAS iOS build configuration).

Test status: overnight CI runs on the redesign and theme branches reported Jest render test failures (GitHub failure notifications, December 7); the cause has not been diagnosed in this document's record, and a green automated test pass on `release/2.0` is still outstanding. Device builds have not yet been run.

For the beginner-friendly, gate-by-gate design process, see the [BeerPassport Design and Agentic Workflow Playbook](https://docs.google.com/document/d/1nwltm9aiSPS-1RbIBdRHFQ-TtGmtTIZ7/edit). See the [Product Truth and Core Flows brief](https://docs.google.com/document/d/1xBoj88R87cQezZQXDY7u_ViFn7mhUouT/edit) for verified capabilities and remaining dependencies. The [three-direction comparison](https://drive.google.com/file/d/1fw3yG04gymrohpS3WlV0QP7wEWTvLRVe/view?usp=drivesdk) and [Heritage core-flow storyboard](https://drive.google.com/file/d/1LMPvs_MWHFYLbQYUfuNorH8K8gdLx0Ig/view?usp=drivesdk) are visual references, not coded screen specifications.
