# BeerPassport iOS App Store release runbook

**Decision record date:** 2026-12-10  
**Status:** Planning and read-only verification only. This document does not authorize production actions.

## Operating rules

Frank approves each production operation separately and merges all PRs. The following require separate explicit approval immediately before execution: store-signed EAS builds, App Store Connect uploads, production EAS/Firebase/server/Remote Config settings or deployments, production OTA updates, and public App Store release. Do not infer one approval from another. Never grant an admin claim to test the legacy callable. Keep credentials and variable values out of notes.

Every gate below has three evidence states: **Verified live** means observed in a production console or deployment receipt; **Verified in source** means present in the named commit; **Pending** means no current live proof. Do not turn source configuration into a claim about production behavior.

## Baselines

| Surface | Current pinned source | Finding |
|---|---|---|
| Mobile app | `FrankPizz10/beer-passport`, `release/2.0` at `349950abbbe7ccb77fd79a4f4f5212cdbd83717f` | Remote branch SHA, verified 2026-12-10. Local checkout is on another branch and is not the candidate. |
| Firebase deployment repo | `FrankPizz10/beerpassport-cloud-functions`, `master` at `de59bd48d4e8e1bc2c1ff9e9566065c99e06c39e` | Remote master SHA, verified 2026-12-10; contains merged Firestore PR #2 and function change. |
| API server | `FrankPizz10/beer-passport-server`, `release/2.0` at `183c6eecf7a0e97c2b0a624800caacdc17eb923e` | Current source SHA; this does **not** prove deployment. |
| Expo project | Owner `frank_pizz10`, slug `beerpassport`, EAS project ID `451c62c3-bd28-4fc1-8724-1571c640478c` | Verified in source and Expo project page. |
| iOS identity | Bundle `com.beerpassport`; app config marketing version `1.0.12` | Verified in source. Frank must choose the public version after inspecting App Store Connect. |

The failed EAS build used a different source branch/commit (`codex/eas-production-build-release-2-0`, `7e7895fd8cf3e7620e1b283f5fea1a4dce946875`). It is not evidence about a clean build of the pinned `release/2.0` baseline.

## EAS diagnosis and candidate build inputs

The reviewed build [9e4afd7c-9a3e-49d4-9d72-fbe55d7980e6](https://expo.dev/accounts/frank_pizz10/projects/beerpassport/builds/9e4afd7c-9a3e-49d4-9d72-fbe55d7980e6) was iOS / App Store / production environment / production channel / Expo SDK 58.1.1. It failed in about 1m12s during app-config resolution, before native compilation or signing.

**First actionable failure:** the worker could not read `GoogleService-Info.plist` at the path configured by the app. Expo’s Google config plugin then could not resolve the expected native config/entitlements.

**How the plist reaches the native config (proposed mobile patch):** create an EAS environment variable named `GOOGLE_SERVICES_FILE` with type **File**, whose uploaded file is the correct `GoogleService-Info.plist`. Expo makes a file variable available to the build job as an environment variable containing the worker’s file path. In `app.config.ts`, override static `ios.googleServicesFile` with `process.env.GOOGLE_SERVICES_FILE ?? config.ios?.googleServicesFile ?? "./GoogleService-Info.plist"`. The final fallback is the existing ignored local file path from `app.json`; it lets local config/prebuild use the Firebase plist present at the mobile repo root. Keep the plist out of Git and never print its contents. Use a separate environment-specific file for each isolated Firebase project; production’s file must match the registered `com.beerpassport` Firebase iOS app. If dev/preview have no isolated Firebase projects and matching files, keep those builds blocked.

**Verification:** locally, confirm the ignored root file exists and run `npx expo config --type public --json`; check that `ios.googleServicesFile` resolves to the local fallback. In EAS, confirm the File variable name/type/scope in the project environment UI, then in an approved non-production/production build log verify that app-config resolution selects the worker-provided file and the Google config plugin reads it without ENOENT. Record the environment name, variable name/type, build ID and successful config-resolution step; do not record the file contents. Expo’s [file-variable guidance](https://docs.expo.dev/eas/environment-variables/faq/) describes the worker-path behavior. Separately verify the Google OAuth web client selection and reversed-client URL scheme against the registered iOS Firebase app.

**Toolchain failure:** the build log ran `npm ci` on Node 20.19.4 / npm 10.9.3, with engine warnings, and the local Expo CLI rejected that runtime (requires Node >=22.13). The repository pins Node 24.22.1 in `.nvmrc`, `package.json` requires Node >=24.3 <25 and npm >=10 <11, and `packageManager` is npm 10.9.4. Keep those project pins. Proposed mobile PR: set the EAS build profile `node: "24.22.1"` (and apply the same explicit pin to any EAS profile that builds this app). Do not change the project to Node 22.

**Image proposal:** Expo’s current iOS image list identifies `macos-tahoe-26.6-xcode-27.2` as a stable image; its bundled Node is 22.23.4, but EAS supports overriding Node in `eas.json`. Pin this image explicitly with the Node 24.22.1 override after confirming Expo SDK 58/native dependency compatibility in an approved preview build. Do not use the `sdk-58` alias without review: the current alias resolves to Xcode 27.1 RC. Apple requires Xcode 26 or later with an iOS 26 SDK for uploads since 2026-04-28 and iOS 13 or later deployment target since 2026-09-09 ([Apple SDK requirement](https://developer.apple.com/support/upcoming-requirements/requirement-20260428a/), [Apple minimum target](https://developer.apple.com/support/upcoming-requirements/requirement-20260909a/)). The candidate image satisfies the Xcode floor; the app’s resolved deployment target still needs source/config confirmation and successful build evidence.

Other build-log findings: `ITSAppUsesNonExemptEncryption` is unspecified; resolve Apple export-compliance answers with Frank before metadata submission. Sentry config reported missing organization/project and no DSN was loaded; decide whether release monitoring is configured and prove events arrive. The previous build log did not provide a successful signing/artifact result. Earlier EAS failures were not compared with full logs during this verification; compare them before closing issue 013.

### Production environment inventory (names, scope, presence only)

EAS project-level definitions were observed; no account-level variables were defined on the account page. Do not put resolved values in this runbook.

| Variable(s) | Observed scope/presence | Gate |
|---|---|---|
| `EXPO_PUBLIC_API_KEY`, `EXPO_PUBLIC_API_URL`, `EXPO_PUBLIC_APP_ID`, `EXPO_PUBLIC_AUTH_DOMAIN`, `EXPO_PUBLIC_EXPO_PROJECT_ID`, `EXPO_PUBLIC_MEASUREMENT_ID`, `EXPO_PUBLIC_MESSAGE_SENDER_ID`, `EXPO_PUBLIC_PROJECT_ID`, `EXPO_PUBLIC_STORAGE_BUCKET` | Project-level definitions scoped to development, preview and production; build log loaded these names. Resolved API and Firebase targets were production in all three environments. | **Blocker:** isolate development and preview from production writes before using either profile. |
| `EXPO_PUBLIC_PRODUCTION_API_URL` | Missing from the EAS development and preview environments; the production environment may omit it | **Guard only:** development and preview need it set to the production API origin so `Constants/env.ts` refuses to start when `EXPO_PUBLIC_API_URL` has that same origin. It is not a request target, and is not required in the production environment. |
| `EXPO_PUBLIC_GOOGLE_WEB_CLIENT_ID` | Missing from reviewed build environment | Verify correct OAuth client and add if source contract requires it. |
| `EXPO_PUBLIC_SENTRY_DSN` | Missing from reviewed build environment | Configure and test if Sentry is the approved production monitoring path. |
| `GoogleService-Info.plist` | Missing from EAS worker source at build time; local working copy file presence does not establish cloud availability | Required native Firebase input for this app config. Use file variable, not pasted text. |
| Legacy unprefixed Firebase variables | Project-level definitions also present across environments | Audit/remove stale names through a separately reviewed config PR/approval; do not assume app code reads them. |
| Account-level variables | None observed | No account/project conflict from account definitions was found. |
| `Protect production environment variables` | Project setting observed off | Frank decides whether to enable; production settings change requires separate approval. |

The current dev/preview profile names and channels do not isolate data. Establish a non-production API and Firebase target or an explicitly approved isolation model before either profile can run. Confirm the emulator flag is development-only; the source parser rejects it outside development. No production emulator setting was observed in the reviewed production build inputs.

### Source configuration and checks

Verified in mobile source at the pinned release SHA: owner, slug, EAS ID and bundle ID above; marketing version 1.0.12; production profile uses remote version source, auto-increment, store distribution, production environment/channel and fingerprint runtime. It does not pin EAS worker Node or image. Native config references `./GoogleService-Info.plist`, Apple sign-in and the app-associated website. Mobile `firebase.json` is local emulator/Analytics CLI configuration; it is not the cloud-functions deployment config.

Required clean-checkout checks (none were run in this planning pass):

1. Checkout exact reviewed candidate SHA; verify clean tree; use Node 24.22.1 and npm 10.9.4.
2. `npm ci`
3. `npx expo install --check`
4. `npm run typecheck`, `npm run lint`, `npm run format:check`, and `npm test` (or repository’s complete test script).
5. Review resolved Expo config and every profile’s environment mapping without printing variable values. For the plist, verify the local fallback and later EAS worker file-variable resolution described above.
6. Add and run a `test:config` case for each of `development` and `preview` where `EXPO_PUBLIC_API_URL` deliberately matches the guard origin supplied by `EXPO_PUBLIC_PRODUCTION_API_URL`; both scenarios must fail during config parsing with the production-target guard message. The current test script covers development but lacks the preview scenario. Separately verify in the EAS dashboard that both environments have the guard variable and that each profile’s app-environment marker matches its EAS build environment. Compare origins privately; do not log or paste values. Then confirm each actual dev/preview API target is non-production before permitting a profile build.
7. After a separately approved build, install signed build on supported physical iOS devices and execute the smoke matrix below.

## Firebase release path

### Services and current evidence

| Gate | State | Evidence / next action |
|---|---|---|
| Firebase project and native iOS registration | Verified live / source | Console project is `beerpassport-b31d8`; iOS app “Beer Passport iOS” is registered with bundle ID `com.beerpassport`. App source references matching bundle. |
| Auth providers | Verified live | Email/Password, Google and Apple enabled in Firebase Authentication. This does not prove device OAuth flows. |
| Billing standing | Pending | Blaze plan observed, payment/billing standing not checked. Frank checks Google Cloud Billing account status and project linkage. A 2026-12-05 report said past due; treat as unresolved. |
| Google OAuth client and URL scheme | Pending | Compare registered iOS app plist client IDs, provider’s web client, and reversed-client URL scheme in Xcode/EAS-resolved config. |
| Apple capability/provider alignment | Pending | Verify Sign In with Apple entitlement in signed app and Apple Developer App ID capability matches Firebase provider. |
| Remote Config | Verified source; live parameters absent | Mobile source uses Remote Config with bundled defaults and version gate fails open. Console showed no published template/parameters. Before release, verify expected minimum/latest values and safe defaults without making an unapproved production change. |
| Analytics | Verified source; live event flow pending | Native Analytics source/config present; console had no events in last 14 days. Test DebugView after signed build; review consent/privacy disclosures. |
| Messaging | Source inventory | Mobile includes Expo Notifications and server has Expo push support. No Firebase Messaging client integration was found in this source review. Verify token registration/delivery on device if notifications are in release scope. |
| Cloud Functions | Verified live | See deployment receipt below. Mobile app does not call callable functions in normal user journeys. |
| Firestore | Verified live publication | Mobile has no direct Firestore data path in the release journeys inspected. Console live rules match remote master rules. |

### Cloud Functions and Firestore

Pinned deployment source is cloud-functions `master` `de59bd48d4e8e1bc2c1ff9e9566065c99e06c39e`. Workflow source `.github/workflows/functions.yml` uses Node 22 and GitHub OIDC / Google Workload Identity Federation. Required repository variables `GCP_WORKLOAD_IDENTITY_PROVIDER` and `GCP_FIREBASE_DEPLOY_SERVICE_ACCOUNT` were present (values intentionally omitted). Trust-provider condition restrictions were not verified; inspect allowed repository/ref/environment claims before relying on this path.

`FIREBASE_AUTO_DEPLOY_ENABLED` was observed **true**. On a master push or manual dispatch from master, the workflow can deploy only `addAdminRole` to `beerpassport-b31d8`; enabling or changing this is a production action. Do not trigger it as part of this runbook.

PR #1 disabled the legacy admin-grant behavior. Workflow run [#11](https://github.com/FrankPizz10/beerpassport-cloud-functions/actions/runs/46793939407) on 2026-12-01, source SHA `de59bd48d4e8e1bc2c1ff9e9566065c99e06c39e`, reports checks and function deployment successful. Firebase Console shows live Gen2 `addAdminRole`, Node.js 22, deployed 2026-12-01 9:19 PM. This is the deployment receipt and matching live function observation; exact Cloud Run revision ID was not captured. Do not test by granting a live role.

PR #2 merged restrictive Firestore rules and emulator tests. The Firebase Console’s currently published rules matched pinned remote `firestore.rules` on 2026-12-10; console showed publication 2026-12-01 9:20 PM. The workflow does not publish rules or indexes. Do not use an older local checkout’s legacy rules as source. If future inspection finds a mismatch, open a separate narrowly scoped remediation PR, run emulator verification, obtain production approval, publish only approved rules, then capture console publication and source SHA.

## API server and data compatibility

Current API source is `release/2.0` SHA `183c6eecf7a0e97c2b0a624800caacdc17eb923e`. The actual deployed API image/source revision and current database migration state were **not established by the evidence collected here**. Do not label this server SHA as deployed. A coordinated production admin workflow on 2026-12-03 succeeded and recorded a migration job and a separate admin deploy job, with snapshot `beerpassport-prod-migration-smoke-20261203`; that receipt does not by itself prove the current API image or full production migration state. Prior hub inventory confirmed a running Lightsail production host and health checks on 2026-12-06, but could not map it to this current server SHA. Obtain the successful server image publication/deploy receipt, live image digest/source attestation, migration ledger/status, and post-deploy health evidence from the server release workflow/AWS before approving mobile rollout.

No server change is yet proven necessary or unnecessary. Before rollout, test the currently installed App Store client and candidate against the same API: Firebase token validation; auth/profile recovery and linking; catalog/search; Tried/Like; collections and server-backed badges; privacy/account deletion; notifications if included; deep links. Cover both client versions in staging. If a server change is needed, deploy backward-compatible API/database changes first; record staging results, migration/backup/restore evidence, owner/revision, health checks, and rollback that preserves both clients. Keep legacy routes and response fields while supported builds use them. Treat server deploy, Firestore rules, Functions and Remote Config as separate operations.

Pending live web checks: validate `applinks:web.beer-passport.com` association response and content type, and the support/privacy endpoints from the actual public website. Mobile source declares the associated domain; source alone does not prove public delivery.

## Apple account and App Store record

App Store Connect redirected to sign-in during this pass, so no account data or signing credentials were verified. Before build/upload, Frank or an authorized App Store Connect operator must capture evidence for:

- Existing BeerPassport app record, numeric App Store Connect app ID, bundle ID, Apple Developer team, and account agreements.
- User role and access to upload/manage builds.
- Active version train, live marketing version and highest uploaded iOS build number.
- Distribution certificate and provisioning profile validity, team, bundle ID, entitlements and capabilities.
- App privacy disclosures and required privacy manifests, export-compliance answers, current age-rating questionnaire, support and privacy URLs, account-deletion pathway and reviewer access.
- Screenshots for required device sizes/localizations, description/keywords/category, contact details, review notes and release notes.

Apple’s updated age-rating questionnaire deadline was 2026-01-31. Verify it is completed in the existing record. Do not invent export-compliance or privacy answers.

## Version and build-number procedure

Frank selects the public marketing version based on the open App Store Connect train; source currently says 1.0.12. Production uses remote build-number management with auto-increment and fingerprint runtime. Before build approval, from a clean checkout of the reviewed release commit, run the read-only command:

```sh
eas build:version:get --platform ios --profile production
```

Record current remote counter, expected allocated number and acceptance in the release record. If it needs correction, first record the current counter, App Store Connect highest uploaded build, and Frank-approved counter value. After separate Frank approval for this remote version-setting change, run the interactive command (there is no `--buildNumber` flag):

```sh
eas build:version:set --platform ios --profile production
```

At the prompts, select iOS / the production profile if asked and enter the approved initial build number. Then explicitly read it back:

```sh
eas build:version:get --platform ios --profile production
```

Capture the readback and compare it with the approved counter and ASC highest uploaded number. Since production auto-increments, confirm the next allocated build number will be acceptable before requesting build approval. Stop on any mismatch. Track marketing version, iOS build number, fingerprint runtime and server API contract as four distinct values.

## Operator checklist

| Owner | Exact action / path | Expected result and evidence | Stop condition |
|---|---|---|---|
| Frank / mobile operator | Review this runbook and choose public marketing version from App Store Connect; verify app ID, team, agreement, role and version train | Dated ASC screenshots/record links with numeric app ID and version/build ceiling | Stop if app record, access, agreements or version train is unclear |
| Mobile maintainer | In EAS project → Environment variables, add `GOOGLE_SERVICES_FILE` as a File variable for each permitted environment, scope the guard-only `EXPO_PUBLIC_PRODUCTION_API_URL` to development and preview, isolate dev/preview API and Firebase targets, and inspect production variable protection | Names, types and scopes recorded without values; local fallback config verified; dev and preview guard tests fail on the production origin and pass for their isolated target | Stop if either profile lacks its guard, can write to production, resolves the wrong Firebase project, or the plist cannot be read during config resolution |
| Mobile maintainer | PR to `release/2.0`: explicit Node 24.22.1 in EAS build profiles; reviewed explicit stable iOS image; resolve config warnings | Frank-reviewed merged PR, clean candidate SHA, Expo resolved config evidence | Stop on Node downgrade, missing plist, wrong Firebase/OAuth identity, unresolved image compatibility or export flag |
| Mobile maintainer | Clean checkout, Node 24.22.1/npm 10.9.4; run checks listed above | Full command output/CI links tied to candidate SHA; all gates green | Stop on any failed check or dirty/different SHA |
| Frank | In Expo CLI, `eas build:version:get --platform ios --profile production` | Captured remote counter and next-number assessment | Stop if counter cannot be reconciled with ASC |
| Frank | Confirm server image/deploy/migration and both-client API compatibility evidence | Deployment SHA/digest receipt, migration ledger, backup/restore, health and staging matrix | Stop if current deployed revision or migration state is unknown, or older app compatibility fails |
| Frank | Separately approve signed build; from pinned SHA run `eas build --platform ios --profile production` | Record build ID, source SHA, image, profile, environment, marketing/build version, runtime, signing result and artifact | Build failure, wrong source/input, wrong signing identity, or unexpected number: stop; no upload |
| Frank | Separately approve upload; select exact successful artifact with `eas submit --platform ios --profile production --id <approved-build-id>` | ASC processing record for exact build; internal TestFlight install of same build | Stop if artifact/build ID mismatch, processing issue or no internal install |
| QA owner + Frank | Execute fresh-install and live-build-upgrade device smoke matrix on supported devices with approved accounts | Device/OS/build records, pass/fail evidence, crash/API telemetry, defects linked | Any data loss, auth failure, crash, privacy issue, incompatible API or silent version-gate block |
| Frank / App Store operator | Complete metadata checklist, choose manual/phased release, submit exact tested build for review after separate approval | ASC submission/review record, approved release mode and release notes | Stop on unresolved metadata/legal/privacy answers or reviewer-access gap |
| Frank + on-call owner | Monitor agreed observation window and metrics; hold rollback owner/contact | Explicit thresholds and dashboard links recorded before release | Pause if crash/API/auth/error or support thresholds exceed agreed limits |

## Release sequence after approvals

1. Merge approved mobile fixes and Frank’s marketing-version choice through a PR into `release/2.0`. Frank merges. Pin a reviewed clean candidate commit.
2. Close source/config/test/server/ASC prerequisites. Obtain separate build approval; execute only the approved production EAS build from that exact commit. Record provenance and signing result.
3. Keep upload separate. After separate upload approval, submit exactly the approved build ID. Verify processing and install that same build through internal TestFlight.
4. Test both fresh install and upgrade from the live App Store build on supported devices: cold launch; Email/Password, Google and Apple sign-in; linking an existing account; profile setup and recovery; session restore; catalog/search; Tried/Like; Passport/collections/badges; Universal Links; version-gate fail-open; crash/API telemetry. Test account deletion only with an approved disposable account in an appropriate environment.
5. Frank approves public release separately. Select the tested build on the intended App Store version, submit for review and use the agreed manual or phased release. Name release owner, observation window, dashboards and measurable stop thresholds before release.
6. Keep Remote Config minimum compatible with the installed app until replacement is available and healthy. Any production Remote Config change is separately approved.
7. Rehearse OTA recovery on preview with matching runtime and environment first. Production OTA is a separate approval. Native defects require a new signed build; compatible JS-only defects may use approved OTA; server/database incidents follow a separate server/data rollback that preserves both clients. Pause rollout, stop further submissions/OTA, preserve logs/build IDs, and route incident to the named owner when a stop condition fires.

## Go / no-go on 2026-12-10

| Decision | Call | Main blockers |
|---|---|---|
| Store-signed iOS build | **NO-GO** | Missing EAS plist; Node 24 worker override not configured; non-production EAS scopes point at production; Apple signing and record access not verified; clean candidate checks absent. |
| TestFlight upload | **NO-GO** | No successful signed artifact from pinned source; App Store Connect access/app ID/build ceiling and signing metadata pending. Upload approval remains separate. |
| Public App Store release | **NO-GO** | Requires successful TestFlight processing/device tests, server deployed revision/migration and compatibility proof, live billing standing, public links/support/privacy checks, metadata/privacy/export review, and Frank’s separate public release approval. |

## Evidence index and official requirements

- [Pinned mobile release branch](https://github.com/FrankPizz10/beer-passport/tree/release/2.0)
- [Pinned cloud-functions master](https://github.com/FrankPizz10/beerpassport-cloud-functions/tree/master)
- [Firebase workflow](https://github.com/FrankPizz10/beerpassport-cloud-functions/blob/master/.github/workflows/functions.yml)
- [Cloud Functions deployment run #11](https://github.com/FrankPizz10/beerpassport-cloud-functions/actions/runs/46793939407)
- [Reviewed EAS build log](https://expo.dev/accounts/frank_pizz10/projects/beerpassport/builds/9e4afd7c-9a3e-49d4-9d72-fbe55d7980e6)
- [Expo eas.json reference](https://docs.expo.dev/eas/json/)
- [Expo iOS build images](https://docs.expo.dev/build-reference/infrastructure/)
- [Apple SDK requirement](https://developer.apple.com/support/upcoming-requirements/requirement-20260428a/)
- [Apple iOS deployment-target requirement](https://developer.apple.com/support/upcoming-requirements/requirement-20260909a/)
- [Apple upload-build guidance](https://developer.apple.com/help/app-store-connect/manage-builds/upload-builds/)

## Planning pass execution record

Read-only verification and documentation preparation only. No npm install/tests, builds, uploads, Firebase/server deploys, production settings changes, OTA updates, live role grants, or public release actions were performed. No mobile source/config edits were made in this phase.
