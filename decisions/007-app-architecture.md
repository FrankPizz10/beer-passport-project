# 007: Feature-oriented app architecture with repo-wide quality gates

- **Date:** 2026-12-04
- **Status:** proposed (implemented in the P0.8 app PR; becomes accepted when the owner merges it)

## Context

By the end of P0.7, the V2 app repo had two structures side by side:
the P0 modules (`api/`, `auth/`, `versionGate/`, `deepLinks/`,
`monitoring/`, `features/beers/`) built to the approved decisions,
and the surviving V1 layout (`screens/`, `Controllers/`, `Models/`,
`Styles/`) that predated them — screens importing controllers,
models, and Firebase directly, the provider tree composed inline in
`App.tsx`, and the V1 code exempt from the lint/format gates under a
tracked "legacy baseline" (1 error + 8 warnings). The hub plan's
P0.8 row calls for documented architecture, feature-oriented folders,
application providers, clear config/API/auth/query boundaries, and a
theme skeleton. The owner directed that legacy code is not exempt
from quality gates on the V2 branch: findings get fixed, not
baselined.

Already-approved decisions this record does NOT reopen (they are
accepted and were treated as fixed constraints): Firebase Auth owns
identity (P0.4 session model); the typed API client owns transport
and TanStack Query owns server state (hub §13.1); one deep-link
pipeline (P0.5); the version gate fails open (P0.3a); monitoring is
scrubbed and classified (P0.6); React Navigation is retained
(hub §14.2).

## Options considered

- **Keep the V1 layout, document it as-is.** Zero churn, but the
  coupling and the gate exemptions remain, and every later package
  (P0.9, P0.10) inherits the split structure.
- **Full rewrite of the app shell** (e.g. adopt Expo Router, new
  state library). Rejected: contradicts TD-1 (targeted relaunch)
  and the retained-navigation decision, and risks behavior that the
  P0.3–P0.6 contracts just stabilized.
- **Dissolve the V1 folders into the structure the P0 program
  already established** (chosen): screens/hooks into
  `features/<domain>/`, composition into `app/`, identity pieces
  into `auth/`, legacy types and helpers into their owning
  boundaries, styling into a bounded `theme/` skeleton; fix the
  lint findings; make the gates repo-wide.

## Proposed decision

Adopt the feature-oriented structure documented in the app repo's
`docs/architecture.md`:

- `app/` owns composition: `AppProviders` (provider tree, order
  documented and pinned by a render test), `RootNavigator` (route
  table), `navigationTypes`.
- `features/<domain>/` owns each domain's screens and hooks
  (auth, home, account, catalog, search, collections, social,
  library; `features/beers/` remains the data-layer reference).
- `Models/` dissolves: Firebase init → `auth/firebase.tsx`, legacy
  payload types → `types/models.ts`, frozen legacy request helpers
  → `api/legacyRequests.ts` (no new functions; endpoints migrate to
  the typed client per the existing plan).
- `Styles/` becomes `theme/`: palette constants, shared styles, and
  a token skeleton (semantic roles mapped onto the current palette,
  passthrough provider). No palette or visual decisions; P0.10 owns
  the styling system behind this boundary.
- Quality gates apply to the whole repository with no legacy
  exemptions: ESLint zero errors and zero warnings (gating),
  Prettier over the whole maintained tree, strict TypeScript, and
  the node + Jest suites. The P0.7 split gate (`lint:strict` +
  informational baseline) is retired.
- Dead code with no callers is deleted, not archived.

## Rationale

The P0 modules already embodied the target architecture; the work
was extending their ownership over the V1 remainder rather than
inventing a second structure. Feature folders put each screen with
the hooks it uses, the composition root makes provider order a
reviewable, testable artifact, and dissolving (rather than renaming)
`Models/`/`Controllers/` puts each file with the boundary that owns
its concern. Repo-wide gates end the two-tier system in which the
least-maintained code had the least checking — the exact code the
relaunch will keep touching.

## Consequences and affected repositories

- `beer-passport` only. No server, admin, web, or functions changes;
  no API contract, route, or identity changes.
- P0.9 (social sign-in) builds on `auth/AuthContext.tsx` in its new
  home; its exported interface is unchanged. (Admin-side P0.9 work
  proceeds independently in `beer-passport-admin`.)
- P0.10 owns the styling system behind the `theme/` boundary
  created here; no visual decisions were taken.
- Known remaining exceptions are documented in the app repo
  (screen-local helper imports and the legacy fetch layer that
  shrinks endpoint by endpoint).
- Native/device verification remains outstanding program-wide and
  is unaffected by this decision.
