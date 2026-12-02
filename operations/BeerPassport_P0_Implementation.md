## 13. Approved V2 engineering decisions

### 13.1 TanStack Query (decision #6 approved)
Use `@tanstack/react-query` v5 with a typed fetch client from the first scaffold. Screens consume domain hooks; hooks consume Query; Query consumes the API client. Configure query keys, stale times, pagination, cancellation, error semantics, safe retries, mutation invalidation and optimistic rollback. Integrate AppState and Expo Network. Scope caches to UID and clear on sign-out/account switch. Permanent stamps require server confirmation. Firebase + Context handles identity; local React state handles UI. Do not add a global state library without demonstrated need.

### 13.2 Official frontend V2 branch
Repository: https://github.com/FrankPizz10/beer-passport. Integration branch: `release/2.0`. Initial task branch: `feature/v2-priority-0-foundation`. Branch search returned no matching release branch on December 2, 2026; verify remote refs and create from main with owner approval. Feature PRs target release/2.0; preserve main as V1 baseline. No direct integration pushes, production deployments, force pushes or merge to main without explicit approval. Add rules to AGENTS.md. Backend has its own separate release branch.

## 14. Priority 0 — frontend foundation and remediation

Status: proposed implementation backlog, based on static repository review and prior project documents, not a successful device build or runtime security audit. Preserve the existing Firebase project, iOS bundle identity, account mapping and supported API contracts. Work against fixtures or isolated preview endpoints; do not modify production user data.

| ID | Evidence / risk | Required work | Acceptance |
|---|---|---|---|
| P0.1 | package.json: Expo 51, RN 0.74.5, React 18; direct imports of packages not explicitly declared | Fresh stable Expo SDK scaffold (SDK 58 candidate; verify compatibility at kickoff), aligned dependencies via expo install, development client, CNG, supported Node, lockfile; remove unused packages; preserve app identity | npm ci, expo install --check, expo-doctor, typecheck, Android/iOS dev builds; no unresolved incompatible packages |
| P0.2 | .gitignore excludes eas.json; Babel allows undefined env; app.json runtime appVersion and dark appearance | Commit EAS profiles, explicit environments/channels, .env.example, Expo public env handling and runtime validation; remote build numbers, fingerprint runtime, light appearance; isolate preview; no privileged secrets in bundle | Clean checkout works from documented config; missing values fail clearly; build/update environment parity; verify signing identities and preview isolation |
| P0.3 | Models/Requests.ts duplicates fetch/token logic, suppresses errors, can send Bearer undefined | Typed API wrapper, status and response validation, normalized errors, cancellation/timeouts, auth and version headers; Query provider and representative queries/mutations; preserve legacy contracts and verify versioned paths before switching | Test 401/403/404/429/5xx, offline, malformed responses, cancellation, cache isolation, rollback and safe retries; no silent failures |
| P0.4 | AuthContext.tsx re-subscribes on mutable state, gates identity on backend; firebase.tsx suppresses startup exceptions; Requests.ts deletes Firebase identity without verifying HTTP success | Stable auth observer, deterministic initialization, separate profile query, explicit session states, signout/account switch cleanup, recoverable deletion orchestration coordinated with backend; establish social auth boundary | Existing UID retained; cold start, signout, backend outage, expired token, rejected deletion, recent-login requirement tested; no live destructive test |
| P0.5 | App.tsx path links vs DeepLinkContext.tsx query ID; no Android HTTPS intent filter | One typed link pipeline, canonical route and legacy aliases, post-auth resume, validate IDs, iOS/Android association configs | Cold/warm/signed-out links, malformed links; verify raw association files and actual store-signed links later with website owner |
| P0.6 | No frontend error monitoring or version gate in tree; errors often only logged | Error boundary, safe logging, Sentry with PII/token scrubbing, network recovery, fail-open minimum-version policy, maintenance and OTA rollback plan | Controlled boot and render failures; mocked config unavailable/invalid/current/obsolete; preview error captured without secrets |
| P0.7 | No workflow/test scripts or test files; lint mutates | CI: npm ci, lint non-mutating, format check, strict tsc, Expo checks, Jest Expo/RNTL, smoke Maestro; scan dependencies/secrets; add independent agent review | CI runs on PRs to release/2.0; smoke app launches on both OSes; auth/API tests pass; actual device evidence recorded |
| P0.8 | Minimal README, no AGENTS.md in app repo, screen/controller coupling | Document setup, architecture, branch policy and test commands; feature-oriented folders, application providers, config/API/auth/query boundaries, theme skeleton | Another agent can start from clean checkout without undocumented variables or unrelated changes |

### 14.1 Sequencing and scope
Start with baseline commit and SDK/config/toolchain; then API/auth/query; then links/reliability; CI and tests begin with first PR and expand throughout. Use a minimal representative beer read and Tried mutation with mocked or staging data. Preserve old route/API inventory; do not silently remove functionality during migration. Social sign-in provider configuration, polished UI, real completion celebrations, catalog expansion, venue partnerships, sponsorship, full website and store submission are follow-up work. Link association hosting and recoverable account deletion are cross-repo dependencies, not frontend-only fixes. The first release binary must include the version gate. Avoid production OTA updates from Git branches by default.

### 14.2 External prerequisites / owner decisions
Confirm EAS/store access and signing credentials; choose Android package ID; establish non-production Firebase and API environments; confirm backend version/error contracts and account deletion semantics. Project hub CURRENT_STATE.md records open Firestore rules finding H1 (deployed status unverified), and stale production database readiness; coordinate verification rather than modifying Firebase or live data. Hub TD-6 version policy is proposed, so do not assume it is deployed. Existing user data continuity is mandatory. Expo Router optional; retain React Navigation unless migration justified. Zod, Sentry and Expo Application recommended; no Axios/Zustand requirement. Confirm branch and merge authorization with owner.

### 14.3 Definition of done
Clean reproducible setup on another machine; committed configuration templates; stable build and update isolation; lint/typecheck/test/Expo checks green; iOS and Android dev client launches; representative API read/write and authentication failure paths tested; no secrets or real user data in fixtures/logs; documented blockers and deviations; independent QA and owner-approved PR to release/2.0. No claims of store-readiness before store-track verification, privacy/deletion compliance and signed builds.

### Sources
- https://github.com/FrankPizz10/beer-passport/tree/main (package.json, app.json, .gitignore, babel.config.js, App.tsx, Controllers/AuthContext.tsx, Controllers/DeepLinkContext.tsx, Models/firebase.tsx, Models/Requests.ts, tsconfig.json)
- https://github.com/FrankPizz10/beer-passport-project/blob/main/CURRENT_STATE.md
- https://github.com/FrankPizz10/beer-passport-project/blob/main/TECHNICAL_DECISIONS.md
- https://github.com/FrankPizz10/beer-passport-project/blob/main/ROADMAP.md
- Drive: October 9 Initial Code Audit and Product and Engineering Plan, November 21 Agentic Development Transformation, December 2 Frontend Relaunch Planning Document.
- https://docs.expo.dev/workflow/upgrading-expo-sdk-walkthrough/
- https://docs.expo.dev/eas/environment-variables/usage/
- https://docs.expo.dev/eas-update/runtime-versions/
- https://tanstack.com/query/latest/docs/framework/react/react-native
