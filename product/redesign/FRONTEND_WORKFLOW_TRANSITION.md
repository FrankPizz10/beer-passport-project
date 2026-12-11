# Frontend workflow transition — audit and plan

Status: active transition plan, 2026-12-11. The CTO approved the code-first direction. This document supersedes procedural requirements in older redesign materials to build or correct every screen in Figma, repeatedly inspect in Chrome, or complete a Figma version before native implementation. It preserves product decisions, security requirements, visual decisions, historical records and existing functionality. Conflicting dated design-status statements must be reconciled against source and the CTO's decisions, not assumed resolved.

## Evidence and limits

- App inspection used local branch `fix/ios-simulator-persistent-derived-data` at `aa25ba6c80111d695946cf8d113db8d5cda62492`; local `release/2.0` resolved to `89b338854628faa0b58c07ec92eb99426f2bc1fa`. Neither is proof of the current remote head or a running build. Recheck the remote release head before implementation.
- Existing hub sources: [redesign index](README.md), product truth, implementation plan, prototype packet, work packets, [prototype handoff](Heritage_Prototype_Agent_Handoff.md), and [Expo recovery plan](../../operations/EXPO_EAS_RECOVERY_PLAN.md). The handoff's parity matrix and asset-provenance goals remain useful; its Figma-first execution steps are superseded.
- [Prototype](https://www.figma.com/design/pCcCoU0GnL98jS7Ose8sVO/BeerPassport-%E2%80%94-Heritage-Prototype?node-id=302-1737) structured overview returned 100 of 608 interactions. It confirms Home, Discover, Updates, Passport, beer detail, save and recovery examples, but is not a complete interaction audit. Reviewer-only controls and example transitions are not production requirements.
- [Target PNG](https://drive.google.com/file/d/1Js4UGtHl98YK26cx-K8OJVAW_kIzuBr9/view) is available as a Drive file; its pixels were not inspected during this audit. [Asset library](https://drive.google.com/drive/folders/1-0qa_qGt72xY0CJYYKQhFpH_uNdSdaKA) contains source sheets, separated art, backgrounds, icons, glassware, badges, and splash assets. Selection, rights, variants and placement remain unverified. Keep originals and record provenance before shipping.
- The prototype packet specifies Home → Discover → beer detail → Tried confirmation → Passport, plus error recovery and collections; illustrative records are not production facts. It calls for return to the originating context and server-confirmed saved/progress states. Reconcile against real app behavior before writing tests.

## Reuse inventory

| Classification | Work | Action |
| --- | --- | --- |
| Retain | React Native/Expo, React Navigation, existing API, auth, deep links and backend contracts | Migrate incrementally; preserve behavior and security. |
| Retain | Heritage direction, prototype, target image, assets, product truth and work packets | Keep as decision/evidence sources; no recreation or deletion. |
| Retain | `theme/`, `useTheme`, Button, AppText, Card and existing Jest/RNTL suites | Extend in place; avoid a competing styling framework. |
| Adapt | Prototype journeys and parity handoff | Extract a concise route/state matrix and automate verified paths; investigate differences individually. |
| Adapt | Existing tokens and screens | Inspect theme source and heritage-theme documentation; document approved vs inferred values and verify contrast, scaling and interaction states. Existing tokens are not proof of visual approval. |
| Replace | Figma-first screen production, repeated browser navigation and open-ended screenshot correction | Use native implementation, deterministic checks and bounded targeted visual review. Figma remains available for unresolved design work. |
| Defer | Full screen migration, new backend contracts, paid tools, full Storybook setup and redesigned social features | Revisit when prerequisites or demonstrated need exist. |

## Documentation reconciliation and operating rules

This file is the active entry point for the transition, alongside the existing redesign index; extend existing files instead of cloning them into a new documentation tree. Update the implementation plan and work packets when each slice is scheduled; preserve their history. Next add a compact evidence-linked matrix covering route, origin/back, auth boundary, parameters, states, design reference, implementation and approval, rather than treating this pilot overview as complete. Add component/token and asset inventories only where existing app docs do not already cover them. Reference `docs/architecture.md`, `docs/heritage-theme.md`, `docs/api-and-data.md`, `docs/ci-and-testing.md` and `docs/environments-and-builds.md` in the app as implementation sources.

Agents should reuse semantic tokens and components; preserve APIs, authentication, accessibility and native behavior; keep fixtures and previews isolated from production; and record significant decisions with evidence. Run static and functional checks before targeted native visual checks. Batch visual feedback, avoid repeated retrieval of unchanged references and escalate unresolved ambiguity. Use Figma selectively, native simulators for native validation, and Chrome only for web behavior or when necessary. No new paid service without approval. Codex implements; bounded independent design exploration may be delegated to Muse when useful; CTO retains product, architecture and merge decisions.

Design status: Heritage is the selected visual direction. Warm paper, dark ink, restrained earned-state gold, editorial serif and legible sans are documented direction, not newly measured PNG values. Color roles and numerical token values must be checked in app source and against approval evidence. The app AGENTS file describes dark colors as placeholders while this checkout's theme source describes Heritage Night as approved; resolve this documented conflict with dated decision evidence before treating either claim as final.

## Tool assessment

- **Expo/native:** app declares Expo ~58.1.2, React Native 0.88.2, expo-dev-client and Continuous Native Generation; use the dev client, Metro/Fast Refresh and existing `npm run ios:simulator` when prerequisites are met. The script may start Docker/backend and Firebase services: inspect its behavior and obtain command approval before running. Xcode 27.2 is installed. The shell reported Node 20.11.0/npm 10.9.1, while `.nvmrc` requires Node 24.22.1; that Node version exists locally. Simulator enumeration failed with sandbox CoreSimulator permission/connection errors; no boot, build, Fast Refresh or screenshot was verified. Android readiness is unverified. [Expo development workflow](https://docs.expo.dev/develop/development-builds/introduction/).
- **Preview fixtures:** propose a minimal development-only component/screen harness with deterministic populated, empty, loading and error cases, gated from production and never bypassing real auth. First inspect existing test seams and agree how the bundle excludes or disables it. No harness exists as a verified outcome of this audit.
- **Storybook:** defer installation; evaluate a small internal gallery first. Choose Storybook only if its maintenance cost is justified and version compatibility tested.
- **Agent Device:** [Expo documents](https://docs.expo.dev/agents/agent-device/) operating an installed app without adding a project library. This suggests compatibility with a dev-client build but does not verify this exact Expo/RN/tool combination; device availability, version and accessibility tree need a local proof. Not installed or run.
- **Maestro:** existing `.maestro/launch-ios.yaml` and Android equivalent are launch smoke tests; the iOS assertion only checks the wordmark. The [recovery plan](../../operations/EXPO_EAS_RECOVERY_PLAN.md) records why that is insufficient and the existing native smoke path needs repair. Maestro was not found on PATH and no flows ran. After deterministic fixtures and a working build, encode signed-out launch, search → detail → confirmed Tried → Passport, recovery and origin/back, using non-production data and stable accessible selectors. Preserve platform-specific test constraints.
- **Screenshots:** `xcrun simctl io booted screenshot /tmp/preview.png` is a proposed milestone check only; simulator access and an actual image were not verified. Avoid visual loops.

## Milestones and dependencies

0. **Reconcile audit:** refresh remote app baseline, inspect target pixels and remaining prototype interactions in focused batches, distinguish approved decisions from proposals, map critical routes/states and asset rights. Record source/uncertainty. No screen marked approved without human review.
1. **Foundation:** amend existing hub and app docs; reconcile Day/Night approval evidence; map existing semantic tokens and shared components to the reference. No new theme framework.
2. **Native setup:** use pinned Node, verify local dev client and both platform paths, establish isolated fixtures and a small preview harness; repair existing Maestro startup. Record build/device/commit evidence. No production auth bypass.
3. **Reference screen:** propose **Discover/search results**, covering search input, beer row/card, metadata and image fallback plus loading/empty/error states, with an existing navigable path to detail. It exercises more reusable patterns than Home while remaining bounded. Use representative deterministic data and preserve real queries/navigation. Run type/lint/tests, native preview and one targeted comparison; obtain CTO visual approval before broad rollout.
4. **Incremental migration:** group Home/Discover/detail, save/recovery/Passport, then collections and remaining existing routes. Use only verified server fields; confirm saved state before celebration and reconcile ambiguous outcomes before retry. Track states, dependencies and approval per screen.
5. **Regression and release:** verify auth, deep links, backend contracts, both platforms and accessibility; encode stable native flows; follow existing release and human approval gates.

Dependencies: reference review and evidence-backed token status → fixture/native setup → reference implementation → human approval → wider migration → full regression. An initial source-only screen matrix can proceed while simulator access is repaired.

## Efficiency and handoff

Track per slice: elapsed implementation time, Figma reads, browser interactions, screenshots, visual correction passes, shared components, automated flows, and screens approved. Establish a baseline only from observable records; do not invent historical counts or token use. In this audit: one structured Figma interaction request, no browser interaction and no simulator screenshot; comparison to previous work is unavailable.

Open items: exact target-image and full prototype extraction; current remote branch and ongoing PR reconciliation; simulator service access; Expo/RN tool proof; image licensing; and conflicting Night approval evidence. None requires reversing the approved workflow. No production changes, installs or native validation were performed.
