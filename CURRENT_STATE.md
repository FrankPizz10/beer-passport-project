# Current State

**2026-12-31:** The [artwork P0 baseline](product/redesign/Heritage_Artwork_Completion_Roadmap.md) and [launch status](LAUNCH_STATUS.md) supersede historical artwork and D3 dispatch statements below. Staging code is merged; actual ingestion, browser/native acceptance and production activation remain separate.

## Heritage 2.0 reconciliation — 2026-12-23

Active navigation/artwork decisions and implementation order are now recorded in [DEC-006/007](LAUNCH_DECISIONS.md) and the single [authoritative Heritage 2.0 plan](product/redesign/Heritage_2.0_Implementation_Plan.md). Four tabs (Home, Discover, Activity, Passport) supersede earlier three-tab language. Managed artwork is a public relaunch requirement; D4a server #82 and D4b admin #71 repair existing work, and D4-D7 precede general A4/A5. D0.1 documentation does not start D1 or mark implementation complete. Mobile #97 merged at `f050d30be28cfab52c8a7b83e23df5fa111d6bdc`; verified integration heads are listed in the plan. Open Hub #38/#44 remain unchanged; preserve their useful QA evidence/reuse inventory while this plan supersedes obsolete sequencing.

Operational snapshot. Keep this file short and update it after every significant working session.

## Reconciliation — 2026-12-06

A documentation pass on 2026-12-06 reconciled this file against the four
repositories and a read-only AWS inventory/SSM inspection of the
production host. The full verified view is in
[SYSTEM_OVERVIEW.md](SYSTEM_OVERVIEW.md). Corrections and updates to the
sections below:

- **P0 program is complete through P0.11.** The Dec-4 appendices above
  describe P0.9 as under review; in fact P0.9 (PR #55), P0.10 (PR #56),
  and P0.11 Firebase Analytics (PR #59) have all merged to the app repo's
  `release/2.0`. P0.8's status is **merged** (the "proposes / under
  review" wording in the appendices and in `ARCHITECTURE.md`/`ROADMAP.md` is
  stale), and TD-12 / decision 007 stand accepted by that merge.
- **Admin analytics exists.** The admin repo's Analytics dashboard
  (GA4, server-proxied) merged to admin `master` on 2026-12-05
  (PR #55). In production the endpoint is currently **broken**: the
  deployed admin API build predates the merge and returns its
  unmatched-route 404, while the Netlify frontend already serves the
  page. See SYSTEM_OVERVIEW §7 item 1.
- **Production host verified.** The running instance is the Lightsail
  host `beerpassport-prod` (Docker + Caddy + Postgres on one box; the
  AWS inventory sees it as an SSM managed node, which is how Lightsail
  instances register). On 2026-12-06 the app API returned 200 on
  `/health` and `/`, the admin API container was healthy, and Postgres
  was accepting connections. The ECS/Fargate service remains at zero
  tasks and the EFS filesystem is not mounted on the host.
- **Step 4/5 status:** Step 4 (instance) is done in fact — the host
  above is running production. Step 5's user-data reconciliation is
  still open exactly as flagged above: the live database's 294 users
  match the expected count, but identity-level verification against the
  preflight manifest has not been recorded. The next action above
  (read-only reconciliation; never run the `--require-empty` loader
  blind) stands.
- **Decisions still open:** D3/D4 were closed by decision 004
  (2026-11-23); the list above predates it. TD-6 (API version policy)
  remains proposed.
- **New risk on record:** on 2026-12-05 the CTO reported Google Cloud
  billing past due with the Firebase project at risk. Unverified in
  this pass; CTO to confirm in the Google Cloud Console.

## Phase

Implementation has begun. Milestone 1 (database available on the Lightsail box) is in progress, executed one step per pull request under the approved deployment proposal (Google Drive, Jarvis/BeerPassport: "BeerPassport Relaunch: Deployment Proposal").

## Work completed so far

- Initial code audit of all five repositories, October 9, 2026, with findings prioritized P0-P3. Source: `BeerPassport_Initial_Code_Audit_Problems_Found.docx` (Google Drive, `Jarvis/BeerPassport`).
- Product and engineering relaunch plan, October 2026. Source: `BeerPassport_2_0_Product_and_Engineering_Plan.docx` (Google Drive, `Jarvis/BeerPassport`).
- This project hub, October 2026: both documents consolidated and reconciled against the current GitHub state.
- Catalog discovery experiment and old-catalog cleanup (PRs #2-#6). Cleanup apply mode ran 2026-10-27; the cleaned catalog (5,894 beers, 1,339 breweries) was reviewed and promoted to the git baseline in `experiments/catalog-discovery/data/` (PR #8), with all source IDs verified preserved.
- Firebase verification, 2026-10-27: project beerpassport-b31d8 (Blaze) holds 309 real Auth accounts (2023-09 to 2026-02, all email/password); Firestore has only a 4-document users collection.
- Milestone 1 step 2 (split across two PRs at Frank's direction): the PostgreSQL schema port landed in `beer-passport-server` (PR targeting `release/2.0`, the server repo's new integration branch), and the scripted catalog import lives in this hub's `db/`. Full local load proof against PostgreSQL 16.2 (exact counts, constraints exercised).
- Milestone 1 step 3 (EFS MySQL recovery), 2026-11-22: the dormant MySQL data directory was recovered in isolation and an isolated test restore passed full verification: 14 tables restored, exact row counts matched the recovered source (10,016 rows total), every table passed CHECK TABLE, and all 13 foreign-key checks found zero orphaned rows. The recovered data itself stays out of git. Firebase Auth UID reconciliation is complete (2026-11-22, by SHA-256 fingerprint comparison; no raw UIDs recorded): 309 Firebase Auth accounts, 299 recovered users, 294 matched profiles, 15 Firebase-only accounts (left as they are), and 5 MySQL-only profiles (preserved in the verified backup and excluded from the step 5 load scope). The production load remains a separate, separately approved step.

- Lightsail status reconciliation (2026-12-01): a read-only AWS inventory found `beerpassport-prod` running in `us-east-1a`. The production Admin users page reports 294 users, with visible row creation timestamps on 2026-11-23. This matches the expected matched-profile count and is consistent with a load, but it does not prove source-ID continuity, relationship integrity, or the seven-table manifest reconciliation. Database identity/content, attached storage, Docker/API setup, backup/restore readiness, and full migration verification remain unverified; no user-level details were copied into this hub. The workspace staging directory `.recovery-local/production-step5` contains the pipeline, matched-profile allowlist, and table-file checksum, but no source SQL dump or production run manifest at that location; this inventory does not rule out another private location.

- Mobile P0.1–P0.7 foundation is on `release/2.0`: Expo SDK 58, validated configuration, typed API and TanStack Query, version gate, Firebase session handling, typed link intake, monitoring, and CI. [Mobile PR #54](https://github.com/FrankPizz10/beer-passport/pull/54) proposes P0.8's feature folders, application composition, theme boundary and repository-wide quality gates. TD-12 remains proposed while the app PR is open. Native build and Maestro evidence remain outstanding. See the [Expo/EAS recovery plan](operations/EXPO_EAS_RECOVERY_PLAN.md).

## Confirmed findings

Findings verified against the current repositories during the hub build (October 2026):

- All five repositories exist under `FrankPizz10` and are readable: `beer-passport`, `beer-passport-server`, `beer-passport-admin`, `beer-passport-web`, `beerpassport-cloud-functions`.
- The audit's repository inventory matches the actual repositories.
- The audit's characterization of the stack (React Native/Expo, Express/TypeScript, Prisma, Firebase Auth, admin site, link website, Cloud Functions) matches the repositories.

One security-relevant finding from the hub verification: the cloud-functions repo's `firestore.rules` allows open read/write on `/users/{userId}` for any caller. Whether those rules are deployed is unverified. Tracked as H1 in [ROADMAP.md](ROADMAP.md#new-findings-from-hub-verification-october-2026); the Firestore side holds only 4 user documents (verified 2026-10-27).

## Decisions made

- Relaunch the existing app; do not rewrite it. (Plan, accepted.)
- Retain the proven stack where practical: React Native/Expo, Node/Express/TypeScript, Firebase Auth, Prisma. (Plan, accepted.)
- This project hub is the central source of truth for the relaunch. (Accepted on creation.)
- D1 hosting: single Lightsail instance (TD-9, [decisions/001](decisions/001-hosting-lightsail.md)).
- D2 database: PostgreSQL (TD-10, [decisions/002](decisions/002-database-postgresql.md)).
- User data continuity, not a restart: Firebase and EFS user data migrate with IDs preserved; EFS and Firebase are frozen until the migrated data is verified (TD-11, [decisions/003](decisions/003-user-data-continuity.md)).

## Decisions still open

- D3 Catalog sources and licensing for external data.
- D4 Imagery sourcing and permission basis per source.
- D5 API compatibility window and versioning policy.

See [TECHNICAL_DECISIONS.md](TECHNICAL_DECISIONS.md) and [ROADMAP.md](ROADMAP.md#decisions-awaiting-approval).

## Blockers and risks

- The EFS MySQL data directory's integrity is verified (Milestone 1 step 3 isolated test restore, 2026-11-22; see Work completed), so the decisions/003 fallback trigger was not met. **Milestone 1 status is stale and requires reconciliation:** this file previously said step 4 was not provisioned, while the 2026-12-01 AWS check found `beerpassport-prod` running. That only proves the instance exists; remaining setup and database readiness are unverified.
- **Production load status is not reconciled.** The committed preflight still says no load was approved or performed and expects zero target users, while the live Admin users page reports 294 users (matching the expected count) with visible creation timestamps on 2026-11-23. Count and timestamp are suggestive, not proof of migrated identity or data integrity. Reconcile the target database and all seven user-table counts against the private run manifest before declaring continuity complete. Do not run the initial loader against a nonempty target. Scope remains the 294 matched profiles; the 5 MySQL-only profiles stay in the verified backup.
- Risk: the legacy catalog (circa 2008 dataset) has unresolved provenance and reuse rights; bulk reuse before the license audit could create legal exposure.
- GitHub Actions for this repo still await the workflow file landing under Frank's own GitHub identity (the Muse app lacks the Workflows permission); test suites run locally in the meantime.

## Next recommended action

Reconcile the running Lightsail instance and production database against the step 4 setup gates and the private step 5 post-load manifest using read-only checks. Record the actual target database and seven user-table counts; do not run the initial `--require-empty` loader unless preflight confirms all seven tables are empty. Any load or repair remains separately gated.

Relevant links: [ROADMAP.md](ROADMAP.md) for the phased plan, [AUDIT.md](AUDIT.md) for all findings, [REPOSITORIES.md](REPOSITORIES.md) for the repo inventory.

## Mobile restoration planning — 2026-12-04

The [Expo/EAS recovery plan](operations/EXPO_EAS_RECOVERY_PLAN.md) is proposed, not executed. Computer inspection found installed Xcode 16.0 cannot launch on the inspected macOS 26.5.2; Frank will handle OS/Xcode updates. EAS credentials/environments remain unaudited; native builds and Maestro evidence remain outstanding. App source now has Expo SDK 58 and P0.6/P0.7 infrastructure on `release/2.0`; older October stack descriptions are historical snapshots. P0.8 is merged to the app's `release/2.0` branch; its repository-wide gates include legacy source. See [issue 013](issues/013-expo-eas-restoration.md) for exit evidence.

## P0.9 social sign-in — 2026-12-04

The admin portion of P0.9 is complete (admin repo, Codex). The mobile portion is implemented on the app branch `feature/v2-social-signin` (from `release/2.0` after the merged P0.8): native Google (iOS+Android) and Apple (iOS) Firebase sign-in with pending-credential account linking, idempotent profile provisioning with a completion screen, the login existence-preflight removed, and provider-only deletion re-authentication recorded as a follow-up. App PR #55 is under review; the profile recovery contract and provider account-linking and deletion paths require fixes before merge. Device verification is outstanding: the provider flows require a rebuilt dev client (the native modules cannot ship via OTA) and Frank's Firebase/Apple console setup (Google provider + OAuth clients + fingerprints, Apple provider + App ID capability), both documented in the app repo's `docs/auth-and-account-deletion.md`. EAS remains unrestored; no builds or OTA were performed.

## P0.10 design system — 2026-12-04

The mobile styling/design-system architecture (P0.10, §14.6) is implemented on the app branch `feature/v2-design-system` (from `release/2.0` after the merged P0.9): a three-layer token system in `theme/` (primitive palette → semantic roles → shared primitives `Button`/`AppText`/`Card` in `components/`), with typed token categories (colors, typography, spacing, radii, borders, sizing, elevation, motion) and a centralized appearance selection point (`ThemeProvider`). The current light appearance is unchanged value-for-value (parity-tested); the dark theme exists as structure only, with light values as explicit placeholders — no dark palette has been designed or approved, and the app still resolves light only (`userInterfaceStyle` remains "light"). The demonstration migration covers `SimpleCard` and the version-gate screens; feature screens remain on the legacy constants surface and migrate as they are touched. This is an architecture record, not a visual decision: no palette, layout, tab, or page design was approved by this work. Full detail in the app repo's `docs/architecture.md` styling chapter. No builds, OTA, or EAS changes were performed.


## iOS App Store release readiness — 2026-12-10

Current remote release baselines, production evidence, exact operator checklist, and go/no-go decisions are in the [iOS App Store release runbook](operations/IOS_APP_STORE_RELEASE_RUNBOOK.md). Mobile `release/2.0` is at `349950abbbe7ccb77fd79a4f4f5212cdbd83717f`; cloud-functions `master` is at `de59bd48d4e8e1bc2c1ff9e9566065c99e06c39e`; API source `release/2.0` is at `183c6eecf7a0e97c2b0a624800caacdc17eb923e`, but its deployed revision and live database migration state remain unverified. EAS production build is blocked by missing Firebase plist, absent Node 24.22.1 worker pin, and development/preview resolving to production API/Firebase targets. Firebase function/rules deployment evidence is recorded in the runbook; billing standing and Apple account/record/signing access remain pending. Signed build, TestFlight upload, and public release are each NO-GO. This pass did not run tests/builds or change production settings. All production actions require separate Frank approval; Frank merges PRs.


## Launch coordination handoff — 2026-12-14

The dated sections above preserve historical evidence and are not silently rewritten. For active release coordination, [LAUNCH_STATUS.md](LAUNCH_STATUS.md), [LAUNCH_BACKLOG.md](LAUNCH_BACKLOG.md), and [LAUNCH_DECISIONS.md](LAUNCH_DECISIONS.md) are authoritative. They supersede older active next-action statements in this file where they conflict.

Frank confirms the iOS simulator, local Docker services, and seeded local development database are operational; mobile PR [#78](https://github.com/FrankPizz10/beer-passport/pull/78) merged to `release/2.0` at `99a5f1da8b8f1debe1712685f677da7fd6a19ce1`. Frank also confirms Firebase setup and standing, active Apple Developer membership, and access to the existing Expo project. These are owner-confirmed observations, not independent test results. Current iOS marketing version/build are 1.0.12 (17), owner-confirmed. EAS environment/configuration, signing and remote version counters remain unverified. Do not reopen completed simulator restoration; native regression remains BP-013.

Current release posture remains pre-release NO-GO. No production deployment, database continuity verification, backup restoration, signed candidate or TestFlight validation is claimed. BP-002 is ready for read-only evidence reconciliation; BP-003 remains partially verified; BP-004 is ready for source configuration work. M1 production readiness remains open and M2 Heritage implementation can proceed alongside it. BP-101 is the next recommended mobile task.

The five decisions accepted by Frank on 2026-12-14 are recorded in [LAUNCH_DECISIONS.md](LAUNCH_DECISIONS.md). This supersedes earlier open D3/D4 wording as a current decision status; historical text remains preserved. DEC-005's 24-hour RPO also conflicts with the 15-minute target stated in open Admin PR #46; the launch status records this for review without modifying that PR.
