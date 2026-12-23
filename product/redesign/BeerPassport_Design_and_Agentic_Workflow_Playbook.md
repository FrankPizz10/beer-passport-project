# BeerPassport Design and Agentic Workflow Playbook

> **Authority update (2026-12-23):** Preserve this playbook's historical design evidence and Muse workflow. Its earlier undecided-navigation language and review gates are superseded by approved DEC-006/007 and the [authoritative Heritage 2.0 plan](Heritage_2.0_Implementation_Plan.md). Frank retains visual approval of calibrated compositions and final product authority.

**Status:** Working playbook for CTO review  
**Prepared:** December 7, 2026  
**Scope:** Product discovery, experience design, prototype, feasibility review, and implementation handoff. This is documentation only; it does not authorize app-source changes, data-model changes, paid services, or release activity.

## How to use this playbook

You do not need to be a designer to lead this work. You make a small number of product decisions; Codex prepares options, explains tradeoffs, and turns the selected option into a reviewable plan. Muse explores visual alternatives and critiques them. Nothing becomes an approved direction until you select it.

We will work in short gates. At each gate Codex presents the artifact, a plain-language recommendation, the remaining uncertainty, and a simple choice such as **Approve / Revise / Defer** or **A / B / C**. If a decision is reversible and within the approved direction, Codex and Muse can make it. Escalate choices that affect brand, navigation, privacy, backend contracts, recurring cost, or release.

### Progress as of December 7, 2026

- Product plan, project-hub records, current mobile API docs, PR #63 metadata/diff, and relevant mobile screens have been consulted.
- Heritage Passport has been selected as the visual direction. Muse recommended it independently; the CTO approved continuing in this direction.
- The five-screen primary-flow concept (Home → Discover → Beer detail → Recovery → Passport saved) received positive CTO feedback (“looks great”). It is still an exploration board, not app code or a complete clickable prototype.
- A source-checked capability map and initial token proposal now live in the [Product Truth and Core Flows brief](https://docs.google.com/document/d/1xBoj88R87cQezZQXDY7u_ViFn7mhUouT/edit).
- Muse’s follow-up critique confirmed the text-pair proposal is strong and identified refinements: gold on cream is only 1.74:1, the proposed cream surfaces barely separate, and the current card border is too faint to do that job. Muse recommends explicit earned/not-yet/locked treatments, a minimum 13 px for secondary copy, visible card structure, and making Home and Passport serve distinct purposes.
- The app follows device appearance, but dark-theme tokens are placeholders. Heritage Night needs a separate proposal and appearance decision before visual signoff.
- A frame-and-state production recipe, reviewed by Muse and corrected for source-aware return paths and timeout recovery, is available in the [Clickable Prototype Build Packet](https://docs.google.com/document/d/1CT_pdCfKam52ICE2WjGi_Gb85Ex3oRwK/edit). Use it to assemble the click-through in Penpot or Figma; it does not approve exact tokens, navigation, or backend behavior.
- The Figma file **BeerPassport — Heritage Prototype** now exists and was inventoried on December 7, 2026 (read through the CTO's Chrome browser; see the Figma working rule below). It has three pages: `01 · Grayscale clickable flow` (the 14 core frames from the Build Packet plus 17 per-source saved-state and retry-recovery variants; prototype wiring is present, spot-checked on the Home frame's Find a beer action, which navigates to Discover · Browse), `03 · Editable components` (primary/secondary buttons, the four tab-bar states, and the original missing-art fallback), and `02 · Heritage Day + Night proposals` (Day and Night Home and Passport frames, the Home frames currently hidden, plus a provisional palette frame). The palette recorded in that frame (Day navy #14283F on cream #F7F1E5; Night cream on navy #101C2B; gold as stamp fill only, never gold text on cream) is labeled provisional in the file and differs from the earlier token proposal; the theme shipped in code (mobile PR #64) is the current implementation truth until the CTO reconciles them.
- **Figma working rule (CTO, December 7, 2026):** agents **read Figma through the CTO's Chrome browser and write through the Figma MCP connector**. The Starter plan caps MCP read calls at 20 per month while write calls are exempt; the December 7 MCP inspection exhausted that cycle's reads in a single session. Batch any unavoidable MCP reads and never spend them on inventory that Chrome can show.
- Follow the [Implementation Work Packets](https://docs.google.com/document/d/1Etgmlv0-fXGjHea94oJ4RQc_0C59dMpU/edit) to move from prototype review to small implementation PRs without losing the API, cost, privacy, and recovery constraints.
- **Next:** assemble and critique the clickable prototype from that packet, then review color/type tokens and navigation together. The app repo has not been edited in this documentation/design pass.

### Current evidence, proposal, and open decisions

- **Verified project baseline:** The mobile app is React Native + Expo with TypeScript and an existing API/service stack. The current PR branch retains Home, Discover, Activity, and Passport tabs; product-plan alternatives and all new information-architecture choices need review against existing routes before implementation.
- **Verified project state:** Mobile PR #63 merged to `release/2.0` on 2026-12-07 and contains the first Home/Discover/Passport slice. It is implementation evidence, not CTO approval of the complete navigation or visual identity.
- **CTO direction decision — Dec 7, 2026:** The CTO selected **Heritage Passport** (“I REALLY like the heritage passport go in this direction”) and responded “looks great” to the focused five-screen concept. This approves carrying the direction and core-flow concept into design refinement. It does **not** approve exact tokens, sample copy/data, or navigation changes.
- **Screenshot evidence supplied by the CTO:** The beer detail failure view shows a generic connection error and Retry above a large blank area. A recovery design should preserve context, explain what failed in human language, offer a useful retry/back action, and keep navigation available.
- **Historical status:** “Modern field journal” was one visual direction. Navigation is now approved in DEC-006; palette/composition values follow current Heritage requirements and require calibration where noted.
- **CTO decisions still open:** Approve or revise color/type tokens and navigation; approve privacy behavior for sharing; approve any new service or material spend; merge and release decisions remain with the CTO.

## What we should design first

Design these five end-to-end flows before adding a long feature list. They tie directly to the product promise—find something good, remember it, see progress, and share intentionally.

1. **The passport ritual:** Find a beer → mark Tried → see the stamp/log confirmation → understand what was added. Make this quick, tactile, and delightful; verify supported behavior before drawing claims such as friends having tried it.
2. **Passport home and next step:** See history, earned items, collections in progress, and a useful next action. The passport should feel like a personal record, not a generic dashboard.
3. **Beer detail and recovery:** Open a beer → see supported details and history → mark Tried, or recover from loading/error while keeping the beer and return path in context.
4. **Guided discovery:** Search or browse an approved collection/trail → understand why a result belongs → open its beer detail. Curated trails are a design hypothesis; confirm collection authoring/catalog support in the project docs first.
5. **Collection completion ceremony:** Understand the goal and progress → find the next item → finish → receive a server-confirmed badge/stamp with a calm, satisfying celebration.

Friend activity is valuable but follows these core flows. Treat it as the next design slice after confirming privacy defaults, API support, and the core passport loop. The product plan’s Friends flow remains in scope for later feasibility mapping.

For each flow, include success, first-use empty, loading, offline, error, retry, and return paths. If a feature lacks API support, mark the screen as **prototype-only / dependency open** rather than implying it is ready to ship.

## The step-by-step process

Each step has a tangible artifact and a gate. Keep work in one Figma file and one decision log in Drive to avoid scattered drafts.

### Step 0 — Set up one source of truth

**Codex does:** Create a concise brief, collect the existing product plan and repo/hub references, record the screenshot issue, and list unknown contracts. Keep proposal vs. verified behavior labeled.

**You do:** Nothing in the design tool yet. Review one page that says who the app is for, what the first successful minute looks like, and what is explicitly out of scope.

**Artifact:** `00 Product brief` page in the design file plus the Drive decision log.

**Gate:** You approve the user goal and the first-release focus. Do not choose a palette or add new paid software here.

### Step 1 — Inspect the current experience and evidence

**Codex does:** Walk every existing screen in the current app/release line, inspect relevant API contracts and the project hub, and map visible behaviors to the five flows above. Capture screenshots and note what is working, confusing, missing, or blocked by data. Do not edit app files during this design phase.

**Muse does:** Review the evidence for comprehension and delight issues; return observations with screen/flow locations, not replacement feature speculation.

**You do:** Try the same journeys once, if convenient, and label each snag “must fix,” “nice,” or “unclear.” No design skill needed.

**Artifact:** Current-state journey map and evidence list with verified / inferred / unknown labels.

**Gate:** Confirm the problem list, not a proposed solution.

### Step 2 — Agree on the product priorities

**Codex does:** Score candidate work on user value, repeat use, feasibility with existing contracts, cost, and privacy/moderation burden. Bring no more than three priority options.

**Muse does:** Challenge whether the chosen flow feels rewarding and simple, and identify where features compete for attention.

**You do:** Choose the top three jobs the relaunch must make excellent. Recommended starting order: find/log; see personal progress; return to a meaningful next step. Social activity follows only if privacy and data support are clear.

**Artifact:** One-page priority stack: P1 now, P2 later, deliberately deferred.

**Gate:** Approve sequence and explicit non-goals. Barcode, location/venue search, generated recommendations, AI chat, streaks, and public leaderboards remain deferred unless evidence changes the cost/value case.

### Step 3 — Draw the flow before the screens

**Codex does:** Turn each priority into a simple node-and-arrow journey with taps, decisions, and every empty/loading/error/retry state. Show where the app calls an existing API and mark unknowns.

**Muse does:** Critique the number of choices, backtracking, and moments where a user would wonder what happened.

**You do:** Read the flow as a story. Ask: “Can I tell what happens after I tap this? Can I recover if it fails?” Approve or request a correction in plain language.

**Artifact:** Approved flow maps for the five flows in a Figma page or Mermaid diagrams in Drive.

**Gate:** Flow and privacy behavior approved before detailed visual work.

### Step 4 — Pick a visual direction from three concrete options *(direction selected)*

Codex and Muse should prepare three moodboards in the same frame size, each showing color/material cues, type pairing, card treatment, beer-art approach, and one sample Home card. Do not ask you to invent a style from a blank canvas.

| Option | Visual idea | Strength | Tradeoff |
|---|---|---|---|
| **A. Heritage passport** *(selected by CTO; Muse recommended)* | Ink navy and cream paper; restrained gold only for earned stamps/badges; expressive display serif with a clean sans; stamp motif used sparingly | Most directly expresses the original passport ritual and can feel ownable and premium | Can look old-fashioned if surfaces and decoration dominate; missing product art makes typography/layout quality essential |
| **B. Modern field journal** *(existing plan proposal)* | Warm paper, confident ink, restrained botanical/metal accent, editorial labels and tactile collection marks | Welcoming, flexible, and consistent with the earlier product proposal | Can resemble current craft beverage branding and rely too heavily on photography/texture |
| **C. Clean taproom minimal** | Light or dark neutral surfaces, large clear type, a single vivid beer accent, generous space, crisp data cards | Leanest to build with existing primitives and easy to scan | Could feel generic; needs a recognizable passport/stamp signature |

These are starting hypotheses, not approved palettes. Each direction should use generic beer entries and original shapes; do not copy a brewery’s label art or an existing app’s brand.

**Decision recorded:** Proceed with **A and C’s restraint**—make the personal stamp the signature while keeping the layout disciplined. Muse independently recommended this combination because it foregrounds the passport ritual; the CTO selected it. Codex will propose exact tokens and navigation as separate review items, not assume approval from this direction choice.

**Concept comparison board:** [View the generated three-direction comparison in Google Drive](https://drive.google.com/file/d/1fw3yG04gymrohpS3WlV0QP7wEWTvLRVe/view?usp=drivesdk). It is a visual aid only: generated sample data and the illustrated tab labels are not requirements or approval of navigation. Use it to compare tone and craft; build the production prototype from verified flows and catalog data.

**Focused Heritage core-flow storyboard:** [View Home → Discover → Beer detail → Recovery → Passport saved](https://drive.google.com/file/d/1LMPvs_MWHFYLbQYUfuNorH8K8gdLx0Ig/view?usp=drivesdk). The CTO responded “looks great.” Sample beer facts, progress, exact copy, and the three illustrated tab labels remain illustrative. See the [Product Truth and Core Flows brief](https://docs.google.com/document/d/1xBoj88R87cQezZQXDY7u_ViFn7mhUouT/edit) for what is verified and what still needs server confirmation.

**You did:** Selected Heritage Passport and responded positively to the focused five-screen concept. The direction-choice gate is complete. Review the proposed token sheet and navigation separately at their own gates.

**Artifact:** Three comparable moodboards with recommendation and tradeoffs.

**Gate status:** Complete for the visual direction. Exact tokens and navigation remain unapproved; do not treat a concept image as a build-ready specification.

### Step 5 — Build low-fidelity screens and a clickable prototype

**Codex does:** Create a screen inventory and ensure each screen supports the approved flow. Use grayscale boxes and real-ish labels first; keep layout changes separate from color exploration.

**Muse does:** Suggest hierarchy, microcopy, and one or two rewarding moments. Avoid decoration that slows scanning or obscures the main action.

**Screens to prototype:** Home (start/resume), Discover initial/search/results, Beer detail success and failure/recovery, Tried confirmation, Passport/history (permanent record), collection detail/progress, existing Activity/Notifications and friend/profile entry points. Add a Home-versus-Passport comparison frame so duplicate content is obvious. Keep the four-tab route inventory as the recommendation while the CTO reviews it; the three-tab storyboard is only a visual reference.

**You do:** Click the prototype on a phone-sized canvas and try the first-log and failed-detail journeys. Codex can record your spoken/plain-language feedback; you do not need to annotate precisely.

**Artifact:** Clickable grayscale prototype, with states and a short “what changed” note.

**Gate:** Approve flow, hierarchy, and recovery behavior before high-fidelity styling.

### Step 6 — Check the prototype with real people

Use five people who enjoy trying beer or tracking collections. Ask them to complete two tasks without explaining the UI: “Find a beer and record that you tried it” and “Find what to do next in a collection.” Include one person unfamiliar with the app if possible. Do not collect sensitive information; do not pay for a research platform.

**Codex does:** Prepare a 10-minute test script, consent-friendly note sheet, and issue ranking. Summarize friction, not personal details.

**Muse does:** Independently review the prototype for unclear labels and non-obvious feedback.

**You do:** Observe silently, then ask what they expected. You do not need to run a formal usability lab.

**Artifact:** Findings ranked by blockers, repeated confusion, and polish opportunities; updated prototype.

**Gate:** Do not proceed with any flow that repeatedly prevents a person completing the core task. If recruiting five is difficult, start with three and label the evidence accordingly.

### Step 7 — Apply the approved visual system

**Codex does:** Define a small light and dark token proposal (surface, text, action, accent, semantic states, spacing, type scale, radius, elevation, motion) and map it to existing shared components. Provide a contrast worksheet for actual text/background pairs. The current gold is decorative on cream; show earned stamps with a gold fill plus navy icon/label and explicit “Earned” text. Give “Not yet” and “Locked” their own labeled treatments. Do not rely on color alone. Increase card separation with tested surface/border choices, not shadow alone. Check text scaling, touch size, VoiceOver/TalkBack names, focus/selection visibility, and reduced-motion behavior. Use project-native design tokens where feasible.

**Muse does:** Refine artwork, editorial details, interaction feedback, and expressive but restrained moments. Propose original vector style illustrations with a fallback when an image is missing.

**You do:** Review one light Home screen, its Passport counterpart, one beer detail state, and the dark-appearance option as a small package. Codex gives one recommendation and only the material choices (appearance behavior, exact palette/type, navigation). Then apply the selected rules consistently in the design file.

**Artifact:** Approved design-system page and high-fidelity key screens.

**Gate:** Palette, type, illustration style, and motion approved before app implementation begins.

### Step 8 — Prove feasibility and cost before promising a feature

**Codex does:** Compare every prototype action against app code, API routes, database model, and server behavior. Produce a matrix with `existing`, `client work`, `server work`, `new contract`, `privacy review`, and `unknown` columns. Identify lowest-cost reuse paths and call out unavailable data explicitly.

**Muse does:** Review whether removing or postponing a dependency preserves the user value.

**You do:** Decide on material new data, privacy, provider, or recurring-cost choices. Default is reuse existing services and no paid API.

**Artifact:** Feasibility and cost matrix, updated feature scope, and dependency owners.

**Gate:** Every P1 has an owner, acceptance condition, and no hidden service cost.

### Step 9 — Prepare small implementation packets

**Codex does:** Split approved design into independent, reviewable feature packets with exact screens, states, API assumptions, acceptance criteria, analytics rules, and screenshots to capture. Each packet should fit a bounded PR and have a rollback path.

**Muse does:** Implement assigned app work through the project’s approved feature-branch/PR workflow after design approval. Work in parallel only on non-overlapping slices. Codex reviews diffs, edge cases, contracts, accessibility, and verification evidence. The CTO alone merges.

**You do:** Approve the implementation sequence and any contract or spend decision. Review visual evidence and merge decisions; Codex/Muse handle routine detail.

**Artifact:** PR-ready task packets linked to approved prototype frames and decision log.

**Gate:** No implementation ticket relies on an unresolved palette, navigation, privacy, or API decision.

### Step 10 — Validate and release in small steps

**Codex does:** Define checks for first log completion, search success, collection progress, error recovery, crash-free sessions, privacy-safe event payloads, and service spend against baseline. Verify iOS and Android with synthetic/staging accounts before asking for release decisions.

**Muse does:** Run a focused UX pass against the prototype and implementation acceptance criteria; report regressions with evidence.

**You do:** Decide test cohort, production timing, and any marketing or public launch.

**Artifact:** Release readiness note with checks, known gaps, cost snapshot, and rollback plan.

**Gate:** Separate written CTO approval is required for merging (CTO responsibility), production flags, OTA publish, or store submission.

## Recommended tool stack (default spend: $0 incremental)

| Tool | Use it for | Plan |
|---|---|---|
| **Penpot** *(cost-first default)* | Flows, moodboards, wireframes, design tokens, and clickable prototype | Free/open-source option; test export/collaboration workflow with one sample screen before settling on it. |
| **Figma Starter** | Alternative if its editor/tutorial ecosystem makes review easier | Start free. Keep one project file with up to three pages: Brief & Foundations, Flows, and Prototype & System. Starter currently limits shared files to three pages; check the official plan before relying on team libraries or inviting a larger team. Upgrade only if a specific limit blocks the approved process. Agent access rule: the Figma MCP connector allows only 20 read calls per month on Starter (writes exempt), so agents read Figma through the CTO's Chrome browser and write through the MCP connector. |
| **tldraw / Mermaid** | Fast flow sketching before screen design | Use only if it is easier to explain a flow; keep final approved flows in the shared design file or Drive. |
| **Google Drive** | Approved strategy, decision log, usability findings, and implementation packets | Keep one folder and clear filenames; link source artifacts instead of duplicating them. |
| **GitHub project hub + mobile repo** | Verified contracts, issue/task packets, code, PRs, and review evidence | Existing services; do not treat a draft PR as product/design approval. |
| **Expo development build + iOS Simulator / Android emulator** | Later implementation and device-sized QA | Existing app toolchain; only use after design gates. Check device behavior on both platforms. |
| **Muse (existing access)** | Generate competing visual concepts, critique copy and flow, and act as independent design reviewer | No new subscription assumed. Ask for alternatives and critique, not unbounded feature invention. |
| **Codex** | Repository evidence, user journeys, API feasibility, decisions, tickets, implementation/review coordination | Existing agent access; constrain each task to a named artifact and acceptance check. |
| **Five volunteer testers** | Lightweight prototype feedback | No paid research SaaS. Use a short script and do not retain personal details. |

Do not add barcode/venue/AI/recommendation vendors, paid asset libraries, or analytics products in the first P1 plan. First inspect actual quotas and bills for existing services. Figma and Penpot plan details are subject to change; verify before committing spend: [Figma pricing](https://www.figma.com/pricing/), [Figma Starter overview](https://help.figma.com/hc/en-us/articles/13838684089751-Starter-plan-overview), [Penpot pricing](https://penpot.app/pricing). For inspiration and temporary moodboards only, free palette tools, Google Fonts, and free icon libraries can help; confirm font/image/icon licenses and never treat moodboard photography as production-safe catalog art.

## Agent ownership and decision rules

### Codex owns

- Source gathering from the Drive plan, project hub, and mobile repo.
- Evidence labels and current-state flow maps.
- Prioritization, design requirements, edge-state coverage, contract feasibility, and cost matrix.
- Converting CTO choices into Figma-ready descriptions and small implementation tickets.
- Reviewing Muse output and implementation PRs against the approved plan.
- Asking for CTO input only where a choice materially changes product direction, privacy, contracts, or spend.

### Muse owns

- Fast, contrasting moodboard options and original visual treatments.
- UX critique of labels, hierarchy, delight, and recovery states.
- Drafting the product truth sheet and candidate flow maps; Codex cross-checks capability claims against authoritative repo/API evidence before we call them verified.
- Bounded implementation slices after the prototype is approved, routed through PRs.
- Independent review evidence where assigned.

### CTO owns

- Product promise and top priorities when tradeoffs are material.
- Selecting a visual direction and approving navigation changes.
- Approving color/type/art direction and social visibility defaults.
- Approving new API/data contracts, any paid service/recurring spend, and production/store changes.
- Merging PRs.

Codex should avoid asking you to make low-impact decisions one at a time. Bundle each gate into one short review with at most three clear options and a recommendation. Once approved, Codex should carry the decision forward consistently.

## Copy-paste prompts

### Muse: create three concepts

```text
You are the senior mobile product designer for BeerPassport. Create three clearly different visual directions for a premium-feeling beer discovery and personal tasting passport app. The directions are: modern field journal, contemporary taproom, and collector’s shelf. Use the same sample screens in each: Home, Discover results, beer detail, and passport progress. Focus on hierarchy, typography character, color/material cues, original beer-style artwork, and a satisfying “Mark tried” moment. Keep the existing React Native + Expo app, existing APIs, and near-zero new operating cost. Do not invent API capabilities; label dependencies. The field-journal palette and four-tab navigation are proposals, not approved decisions. Return a comparison with strengths, tradeoffs, accessibility risks, and a recommendation. Make the frames comparable and specific enough for a non-designer to choose A/B/C. Do not edit app source files.
```

### Codex: turn the chosen direction into a buildable brief

```text
Using the CTO-approved BeerPassport visual direction and flow maps, inspect the mobile repo and project hub. Do not edit app files. For each screen/action, list existing behavior and API evidence, UI-only work, server/data dependency, privacy/accessibility checks, loading/empty/offline/error/retry states, and measurable acceptance criteria. Mark verified facts separately from assumptions. Recommend the smallest feature-sized PR sequence and identify any decision that still belongs to the CTO. No paid service or new backend capability should be assumed.
```

### Muse: critique a prototype

```text
Review this BeerPassport prototype as an independent mobile UX reviewer. Do not redesign from scratch or invent backend behavior. Score each of these from 1–5 with one reason: first-use clarity, search-to-log speed, progress comprehension, error recovery, accessibility/readability, premium visual feel, and privacy cues. Identify the three biggest blockers and exact screen/state where each occurs. Check the supplied failed-beer-detail screenshot: the recovery state should not strand the user on a blank page. Suggest the smallest fixes first. Do not edit app source.
```

### Muse: stress-test Heritage tokens and information hierarchy

```text
Review the BeerPassport Heritage Passport proposal and its actual color-pair contrast worksheet. The app currently follows device appearance, and dark-theme tokens are placeholders. Do not treat any exact token or tab layout as approved. Verify the listed contrast math, flag any text or state that uses gold on cream, and recommend clear earned / not-yet / locked stamp treatments that do not rely on color alone. Check whether Home (start/resume) and Passport (permanent personal record) have distinct jobs, whether cards separate clearly without heavy shadow, and whether the four-tab route inventory remains understandable. Return the three highest-impact corrections and the smallest design artifact to review next. Do not edit app source or invent API capabilities.
```

### CTO review template (Codex prepares this each gate)

```text
Decision needed: [one sentence]
Recommendation: [A/B/C and why]
Options: [plain-language tradeoffs]
Artifact: [link]
Verified facts: [short list]
Still unknown: [short list]
Cost / privacy / API effect: [none or exact impact]
Reply with: Approve [option] / Revise [specific change] / Defer.
```

### First concept prompt: Heritage Passport

```text
Act as a senior mobile product designer. Using the BeerPassport product truth sheet I will paste below, create one first visual concept for a Heritage Passport direction: (1) a moodboard described in text (materials, textures, reference products), (2) a proposed token sheet with names and hex values for ink navy, cream paper, gold reserved only for earned stamps/badges, plus functional success/error colors, (3) type choices from Google Fonts only, and (4) three screen concepts: Passport home, Mark Tried confirmation, and collection completion. Use the existing React Native + Expo app and keep components feasible with a small shared system. Do not invent backend features. Use sample data only where contracts are unknown and label it clearly. This is a proposal for CTO review, not approval; do not edit app source files. Include a simple accessibility/readability check and tell me what decision I need to make next.
```

## Design acceptance checklist

- A new user can search, mark a beer Tried, and find the entry in the Passport without instruction.
- Every screen has a clear next action and a clear back/recovery path.
- A beer detail failure preserves context and offers a useful retry or return route; it never leaves unexplained blank space as the only content.
- Loading, no results, empty collection, offline, error, and success states are designed and have plain-language copy.
- Personal tasting notes are private by default; any sharing is explicit and understandable.
- Search text, tasting notes, names, and precise location are not sent as analytics payloads.
- Artwork is original or has documented permission; missing images still produce a deliberate card.
- Text remains readable at larger system sizes; tap targets and screen-reader labels are checked; motion can be reduced.
- No external data/API or recurring cost is required for P1 unless the CTO approves a costed case.
- The selected visual direction and navigation are explicitly recorded as approved before implementation tickets are assigned.

## Sources and project references

- [BeerPassport 2.0 Product Redesign and Feature Plan (Drive)](https://docs.google.com/document/d/1NYyXpmquDjGi_xyrRfzpATud4IrrJTe3/edit)
- [BeerPassport Product Redesign Implementation Plan (Drive)](https://docs.google.com/document/d/164EpsB2WdSIDvzgazw5Iev_WasP2qdlb/edit)
- [Project hub current state](https://github.com/FrankPizz10/beer-passport-project/blob/main/CURRENT_STATE.md)
- [Project hub roadmap](https://github.com/FrankPizz10/beer-passport-project/blob/main/ROADMAP.md)
- [Mobile V2 repository](https://github.com/FrankPizz10/beer-passport/tree/release/2.0)
- [Mobile redesign PR #63](https://github.com/FrankPizz10/beer-passport/pull/63) — merged implementation evidence, not design approval.
- [BeerPassport Product Truth and Core Flows](https://docs.google.com/document/d/1xBoj88R87cQezZQXDY7u_ViFn7mhUouT/edit) — verified capabilities, proposed flows, and dependencies.
- CTO-provided screenshot, Dec 6, 2026 — beer detail connection error and blank content area; use as an error-state design reference.

This playbook organizes design and implementation decisions. App behavior, APIs, platform rules, and service pricing must be re-verified when implementation work starts.
