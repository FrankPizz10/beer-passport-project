# Expo, EAS, development, and release recovery plan

Date: 2026-12-04. Status: **proposed execution plan; documentation only**.
Owner: Frank. Coordination/review: Codex. Implementation: Muse through focused PRs.

Goal: restore a repeatable path from a clean checkout to a working app on both
platforms, then to controlled store releases. This plan does not authorize cloud
configuration, credentials, paid services, native builds, submissions, or updates.
Frank will perform macOS/Xcode updates himself. Only Frank merges PRs.

## 1. Evidence and immediate recommendation

Use **EAS cloud builds for native binaries**, **local Metro for daily JS work**,
and **self-contained preview builds for Maestro**. Keep GitHub Actions as the
fast PR gate. Repair local Xcode in parallel, so cloud iPhone development can
unblock before local iOS compilation. Validate this proposal with one successful
build and launch per platform before automating it.

### Verified on December 4

| Area | Observation | Consequence |
|---|---|---|
| Mac | Apple silicon, macOS 26.5.2, roughly 149 GiB available at inspection | Hardware is not yet shown to be the blocker; space is a snapshot |
| Xcode | `/Applications/Xcode.app` contains Xcode 16.0; selected developer directory points there | Installed does not mean usable |
| Computer inspection | Launch failed with `kLSIncompatibleApplicationVersionErr` | Replace/update the incompatible Xcode; do not repeatedly reinstall dependencies |
| Simulator CLI | `simctl` exists, but runtime enumeration failed with CoreSimulator connection errors and sandbox log-access restrictions | No working runtime is verified; rerun after Xcode repair outside the agent sandbox before diagnosing a separate simulator defect |
| Local tools | Default terminal Node 20.11.0/npm 10.9.1; EAS executable present; Java runtime not found; adb and Maestro not found on PATH | Establish the app toolchain; Android SDK/JDK and Maestro availability remain to be established |
| Mobile source | `release/2.0` inspected at `ade1e4adc21892b15ee98d621118809cc7c6128d` | Recheck after P0.8/P0.9 merge; paths may move |
| App config | Expo ~58.1.1, RN 0.88.1, development client, CNG, fingerprint runtime, three EAS profiles/environments/channels, remote build numbers | Source configuration exists; successful native builds do not follow from that |
| Monitoring | Sentry module and Metro integration exist; EAS variables intentionally held | First restored native builds must include and verify this integration |
| CI | PR #53 integration commit `aa2e753` passed five CI jobs; Maestro runtime/device evidence deferred | JS export is not a native launch test |

Sources for source facts: [mobile release](https://github.com/FrankPizz10/beer-passport/tree/ade1e4adc21892b15ee98d621118809cc7c6128d),
[eas.json](https://github.com/FrankPizz10/beer-passport/blob/ade1e4adc21892b15ee98d621118809cc7c6128d/eas.json),
[environment runbook](https://github.com/FrankPizz10/beer-passport/blob/ade1e4adc21892b15ee98d621118809cc7c6128d/docs/environments-and-builds.md),
[CI run](https://github.com/FrankPizz10/beer-passport/actions/runs/47393641593).

**Not audited in this session:** Expo account access/plan, actual EAS variables,
channel mappings, signing credentials, store memberships, cloud build history,
physical devices, Android SDK directories, or deployed backend/Firebase settings.
Do not mark these ready based on committed templates. Mac inspection changed no
system settings and installed nothing.

## 2. Frank's Mac steps, in order

1. Back up the Mac and preserve uncommitted work and locally stored credentials.
   Keep power connected and allow time for restarts.
2. Check the [Apple Xcode compatibility table](https://developer.apple.com/xcode/system-requirements)
   and the supported Expo SDK/build-image toolchain together. Pick a **stable**
   Xcode supported on the intended macOS. Do not select a beta just because it is
   newest. Xcode 16 supports older macOS releases than this machine now runs.
3. Open **System Settings → General → Software Update**. Install the stable
   macOS update offered for this Mac if needed for that Xcode, then restart.
   If a supported stable Xcode runs on the existing OS, a major OS upgrade is not
   a prerequisite just to repair Xcode. See [Apple's update instructions](https://support.apple.com/en-us/108382).
4. Update/install Xcode from the Mac App Store or Apple Developer downloads.
   Open it yourself, accept its license, and let required components finish.
5. In Xcode Settings, select its Command Line Tools installation and download
   an iOS Simulator runtime. Launch a simulator and verify it boots.
6. In Terminal, run these read-only diagnostics and share failures:

   ```sh
   sw_vers
   xcode-select -p
   xcodebuild -version
   xcrun simctl list runtimes
   xcrun simctl list devices available
   ```

   The selected directory must belong to the updated Xcode. If it does not,
   correct it in Xcode Settings; an agent changing it through Terminal follows
   the command-approval policy. Recheck after every OS/Xcode update.
7. Establish Node 24 using a version manager and the repo `.nvmrc`; use the
   packageManager-pinned npm (currently 10.9.4). Resolve dependencies' minimum
   Node requirements within Node 24 rather than using an arbitrary old patch.
   Record exact successful versions. Pin a tested EAS CLI version in the repo's
   tooling; the current open-ended `>=16` constraint is not a reproducibility pin.
8. Optional local Android: install Android Studio/SDK/emulator tools and the
   JDK required by the generated Expo/Gradle project. Create an Apple-silicon
   compatible emulator; verify `java -version`, `adb version`, and a booted
   device. Do not assume the old smoke workflow's Java 17 choice is correct for
   the current SDK; validate generated Gradle requirements first.

**Fallback:** cloud-build an iOS development client for a registered iPhone;
local Metro serves its JS. This does not need local native compilation, but
needs Apple signing/membership, device registration and Developer Mode as
applicable. A cloud simulator artifact still needs a working local simulator to
run locally. See [development builds](https://docs.expo.dev/develop/development-builds/introduction/)
and [simulator builds](https://docs.expo.dev/build-reference/simulators/).

## 3. Restore EAS ownership, config, and environments

### Inventory before writing settings

Verify the existing Expo owner/project association and prior build/update history.
Retain slug `beerpassport`, project UUID
`451c62c3-bd28-4fc1-8724-1571c640478c`, iOS ID `com.beerpassport`, Android ID
`com.frank_pizz10.beerpassport`, and scheme `beerpassport`. Confirm Apple team,
App Store Connect record, Play application, keystore/upload key and Play App
Signing certificate. Preserve existing signing identity; do not generate
replacement credentials or a new Expo project as a troubleshooting shortcut.

Audit existing channel-to-update-branch mappings, runtimes, automatic deployment
integrations, credentials expiration, access roles, and remote version counters.
A Git branch named `release/2.0` is not an EAS Update branch or channel. Record
names, statuses and artifact IDs only; never export secret values into the hub.

### Configuration inventory to reconcile

| Configuration | Destination and handling | Readiness requirement |
|---|---|---|
| `EXPO_PUBLIC_APP_ENV` | Explicit matching EAS environment and local development config | Resolved config agrees with profile; crash test disabled outside development |
| `EXPO_PUBLIC_API_URL`, `EXPO_PUBLIC_PRODUCTION_API_URL` | API URL is the request target; production API URL is guard-only and must be present in development and preview | Development/preview API isolated from production; current parser accepts the guard as optional and only rejects a matching production origin when supplied; test both app environments. Making it code-required is a separate proposal that must also configure local `.env` development |
| Firebase public config (`API_KEY`, `AUTH_DOMAIN`, `PROJECT_ID`, `STORAGE_BUCKET`, `MESSAGE_SENDER_ID`, `APP_ID`, optional `MEASUREMENT_ID`, each prefixed `EXPO_PUBLIC_`) | Exact names from current env schema/template | Existing Firebase identity retained; intentional environment mapping documented |
| `EXPO_PUBLIC_FIREBASE_EMULATOR` | Local development only | Emulator accounts cannot reach real backend; never set in preview/production |
| `EXPO_PUBLIC_EXPO_PROJECT_ID` | Public identifier, pending correction/verification | `HomeScreen.tsx` passes `config.expoProjectId` to push registration; correct the template/schema to use the EAS UUID, not a slug/path segment |
| `GOOGLE_SERVICES_JSON`, `GOOGLE_SERVICES_FILE` | EAS File variables; GitHub secrets only if native jobs there actually need them | App config consumes provided worker paths; iOS uses ignored local `./GoogleService-Info.plist` as fallback; validate queue-machine resolution and environment-specific worker/native config without logging file contents |
| `EXPO_PUBLIC_SENTRY_DSN` | Optional public DSN per environment | Approved project, non-production controlled event delivered and scrubbed |
| `SENTRY_ORG`, `SENTRY_PROJECT`, `SENTRY_AUTH_TOKEN` | Non-public build config/token; token secret with minimum required upload access | Symbol/source-map upload works; token absent from runtime bundle and logs |
| Expo automation token | Only trusted build/release automation if needed | Minimum practical access, protected secret, rotation/owner recorded; unavailable to untrusted PRs |
| Apple/Android signing, APNs, FCM v1, store submission credentials | EAS credentials/store or backend secret store according to purpose | Expiry and ownership checked; Firebase native app config is not an FCM service-account key |
| Google OAuth IDs/Apple capabilities and private server credentials | Coordinate P0.9 and Firebase/provider consoles | Development/upload/Play signing fingerprints and provider return domains verified; no provider secret in app/public web config |

All `EXPO_PUBLIC_*` values are extractable from the bundle regardless of dashboard
visibility. Build credentials never use that prefix. EAS file variables are paths,
not the raw JSON/plist string used by the existing GitHub workflow. Current
`app.json` expects local filenames: merely creating file variables will not wire
those paths automatically. Secret variables cannot be relied on for local config
resolution or local update bundling. Keep local `.env` and native config files
ignored. Use environment pulls for available development values and explicitly
provide private local files through an approved secure route. See [Expo environment usage](https://docs.expo.dev/eas/environment-variables/usage/)
and [environment FAQ](https://docs.expo.dev/eas/environment-variables/faq/).

### Isolation is a prerequisite

Channels and display-name suffixes do not isolate Firebase or database writes.
Keep the existing production Firebase project/UIDs intact. For development, use
fixtures/emulators and an isolated local API/database; for preview, establish a
reachable isolated API/database and an explicitly approved Firebase strategy.
A separate non-production Firebase project is a proposal requiring owner approval,
not an implicit identity migration. Native Remote Config/provider behavior must
also be considered; Auth emulator configuration alone does not isolate it.

The existing identifiers are intentionally shared across build profiles. On a
physical device, development/preview installations may replace the production
app and share identity/storage implications. Use a dedicated tester device or a
simulator/emulator; do not promise side-by-side installs. Alternative identifiers
would be a separate owner decision with Firebase/signing/link implications.

## 4. Build matrix and daily development

Proposed profiles below extend the existing three; they are not configured yet.
Environment, distribution and runtime are separate dimensions.

| Profile | Environment/channel | Artifact | Usage |
|---|---|---|---|
| `development` (existing) | development/development | iPhone signed dev client; Android installable dev APK | Physical device plus Metro |
| `development-simulator` (new) | development/development | iOS Simulator dev client (`ios.simulator: true`) | Local Simulator plus Metro |
| `preview` (existing) | preview/preview | iPhone internal build; explicit Android APK | Human QA, embedded JS, no Metro |
| `preview-simulator` (new) | preview/preview | iOS Simulator app with embedded JS, no dev client | Maestro and local QA |
| `preview-emulator` (new) | preview/preview | Android emulator-compatible release APK with embedded JS | Maestro; select/test architectures for the actual runner |
| `production` (existing) | production/production | Store-signed iOS build, Android AAB | TestFlight / Play internal, then controlled release |

For each successful build, record commit, profile, environment name, platform,
SDK/tool versions, build ID, runtime fingerprint, channel, public version/build
number, and evidence URL. Reuse artifacts only when native fingerprint AND
expected JS/update/config revision match; fingerprint alone does not establish
that a preview artifact contains the latest JS. Pin a tested build image and
update it deliberately; do not use a permanently floating image or an obsolete
pin without review. See [build infrastructure](https://docs.expo.dev/build-reference/infrastructure/).

Daily loop after setup (commands are a future runbook, not executed here):

```sh
npm ci
npx expo install --check
npm run typecheck
npx expo start --dev-client
```

Install the matching dev client once, connect the device and Metro over a trusted
reachable LAN, and iterate with Fast Refresh. Use a tunnel only when LAN access
cannot work and account for its exposure/cost. Device `localhost` is the device,
not the Mac: explicitly configure reachable development API/emulator URLs. Keep
fixture mode deterministic and prevent accidental production calls. Expo Go is
insufficient evidence for the native Firebase/Sentry/provider integration.

Rebuild after native dependencies, plugins, permissions, entitlements, SDK or
other native configuration changes. JS-only work usually reuses a compatible
dev client. Keep `ios/` and `android/` generated/ignored under CNG; configure
plugins instead of patching generated native files. P0.8 may relocate source:
refresh examples once its architecture is merged.

## 5. Maestro: close the held P0.7 work

**Recommendation:** repair the existing GitHub manual smoke path first, using
self-contained artifacts; do not add another paid testing service as a prerequisite.
Build on EAS and download the exact APK/Simulator artifact into trusted GitHub
jobs, or build locally on a compatible runner. A physical iOS IPA cannot be
installed into a simulator. Never depend on Metro in release smoke tests.

The current manual workflow uses Debug dev clients without Metro or embedded JS;
the existing wordmark assertion can also pass on the version-gate checking view.
Therefore it does not yet prove the signed-out application became usable.

Implement in a focused PR:

1. Wire the preview simulator/emulator profiles, environment and private files;
   verify embedded JS and startup without Metro. Fix platform runner/JDK/device
   discovery and verify Maestro download/checksum setup against its actual release.
2. Assert a stable accessible login control after gate resolution, not only the
   wordmark. Add test IDs at meaningful shared boundaries without visual changes.
3. Add flows for cold launch, gate allowed/blocked/fail-open with deterministic
   test policy, sign-in/out using disposable non-production identities, and one
   read plus a controlled Tried mutation. Gate destructive/deletion tests behind
   dedicated disposable fixtures, never real users. Cover offline/recovery and
   deep-link signed-out resume; keep provider sheets in device testing where
   automation is unreliable.
4. Run Android and iOS from clean runner/device state. Capture build/run IDs,
   OS/device, test results, failure logs/screenshots, and artifact retention.
   Redact secrets/user content and use synthetic fixtures.
5. Make smoke mandatory before release candidates. After repeatable successful
   runs, add trusted-branch/path-triggered or scheduled native runs with an agreed
   budget; keep fast PR tests on every PR. Do not expose signing or tokens to
   fork PRs. Do not mask flakes with broad retries or continue-on-error.

EAS Workflows' packaged `maestro` job is an **optional later simplification**;
current Expo documentation labels it alpha. Its `maestro-cloud` alternative needs
a separate subscription. Validate account support/cost before adopting either.
Avoid running duplicate native test pipelines. [Expo Maestro jobs](https://docs.expo.dev/eas/workflows/pre-packaged-jobs/#maestro).

Close the hold only when the runtime defect is fixed AND both platforms have
recorded evidence. Emulators do not replace store-signed device verification for
Google/Apple sign-in, push, or associated links.

## 6. Deployment and recovery

```mermaid
flowchart LR
  PR[Feature PR] --> CI[Repo-wide checks and tests]
  CI --> M[Frank merges to release/2.0]
  M --> QA[Preview artifact and Maestro]
  QA --> RC[Store-signed candidate and device checks]
  RC --> A[Frank approves release]
  A --> S[Store submission and staged rollout]
  A --> U[Compatible JS-only OTA if separately approved]
```

### Native releases

Keep `main` as V1 baseline and `release/2.0` as V2 integration. Pin a clean,
reviewed commit/tag for the candidate. Do not release whatever happens to be the
latest moving branch head. Repo-wide lint/format/typecheck/tests include legacy
source per Frank's P0.8 direction; remove the old baseline exemptions as P0.8 lands.

Start build/submission workflows manually with explicit platform, commit, profile
and environment. GitHub protected environments/approval gates and scoped tokens
are proposed when account capabilities permit; if self-approval protection is
unavailable, retain the owner-operated manual procedure. No auto-production deploy
on merge. Validate existing cloud/GitHub integrations before enabling triggers.

Verify production version and remote counters exceed existing store builds;
current app version is still `1.0.12`, not an approved V2 release version. Frank
chooses the public release version. Remote build-number auto-increment is already
configured. Use the tested production binary for TestFlight/Play internal testing;
a preview-env build is not equivalent to a production-config candidate. Test
against production only with an approved bounded account/action plan.

Submission uploads an artifact; store review/test-track/public release are
separate gates. Use TestFlight and Play internal first, then an owner-approved
staged rollout. Confirm store access, agreements, app-signing continuity, export
compliance, privacy manifests/required-reason APIs, privacy/data safety declarations,
account deletion/support URLs, review access, screenshots, SDK/target requirements
and release notes before submission. Verify current store policies at execution.
See [app version management](https://docs.expo.dev/build-reference/app-versions/).

### OTA

First relaunch is a new binary: new native modules cannot be delivered to V1 by
OTA. Keep fingerprint runtime compatibility; never override a fingerprint to
force delivery. Audit the legacy build's update endpoint/runtime/channel before
any production publication. Build number, native runtime and API contract version
remain independent. See [runtime policy](https://docs.expo.dev/eas-update/runtime-versions/).

For a compatible JS-only fix, publish to preview with explicit `--environment
preview` and verify on a matching build. Production bundles must be generated with
production environment values; do not republish a preview API-configured bundle
to production. Use the same reviewed source commit, inspect resolved config and
runtime, and obtain owner approval before a staged production update. Verify
channel mappings rather than assuming same-named branches are connected. Keep
native Firebase files/config consistent for fingerprint calculation. See
[deployment concepts](https://docs.expo.dev/eas-update/deployment/).

Record update group, runtime, environment, channel/branch mapping, commit and last
good artifact. Use an initial limited cohort, inspect crash/startup/API signals,
then expand deliberately; choose percentages and observation windows before the
release. See [rollouts](https://docs.expo.dev/eas-update/rollouts/).

Rehearse rollback on preview: return to a known good compatible update or the
embedded bundle using the supported CLI/dashboard procedure. Plain `eas update`
from a checkout is not proof of rollback. Stop rollout on startup/auth failures
or identity/data regressions. Native defects require a replacement binary and
store action; a DB migration needs its own compatible recovery plan. The version
gate cannot be used to repair a client whose embedded gate is broken. Never raise
the minimum before the replacement is available. [Rollback guide](https://docs.expo.dev/eas-update/rollbacks/).

Evaluate OTA code signing and its plan cost before production OTA is enabled;
record an explicit adopt/defer decision and key-custody plan. It is distinct from
Apple/Android binary signing. It currently requires a qualifying paid Expo plan;
no subscription is approved by this document. [Update signing](https://docs.expo.dev/eas-update/code-signing/).

### Backend and websites

EAS does not deploy this project's Express API or Netlify sites. Keep their own
reviewed deployment paths, staging verification, secrets and rollback procedures.
Ship backward-compatible server changes first; verify V1/V2 contract tests and
data migration/backup readiness before mobile rollout. Coordinate admin provider
auth and companion public pages/association files. Production API/database status
in this hub remains partially unreconciled; a working Expo build does not clear it.

## 7. Missing components to include in release readiness

- **Push:** APNs entitlement/credential and FCM v1 credentials, permission denial,
  token registration/refresh/logout behavior, notification navigation, receipt/error
  handling and a physical-device proof on each platform. Correct the project-ID
  discrepancy before registration testing. [Expo push setup](https://docs.expo.dev/push-notifications/push-notifications-setup/).
- **Social auth:** P0.9 native Google/Apple and admin web flows, linking/re-auth,
  provider cancellation, verified authorized domains, Apple relay/nonce behavior,
  and signing fingerprints for development, upload and Play distribution.
- **Links:** live raw AASA/assetlinks content types/paths, real Play App Signing
  SHA-256 instead of placeholder, Apple team/app association and store-signed cold/
  warm/signed-out link tests; complete support/privacy/terms/deletion/share pages.
- **Monitoring:** Sentry project `frank-pizzella/beer-passport-mobile` recorded in
  the P0.6 runbook; verify DSN/access rather than creating another. Confirm native
  events and source maps/symbols, scrubbed preview event, controlled render recovery,
  offline recovery and rollback signals. Crash trigger stays development-only.
- **Services/data:** isolated test API/database, lawful fixture catalog, server
  auth/authorization, current H1 Firestore rule verification, backups/restore drill,
  existing UID/data continuity, deletion recovery, compatibility with V1 clients.
- **Operations:** cost/quotas/build-minute limits for EAS and macOS CI, Sentry and
  optional testing services; owner-approved spend ceiling before paid automation.
  Avoid rebuilding every commit; reuse validated compatible artifacts deliberately.
  Existing $0–15 infrastructure target is not a quote for mobile build services.

## 8. Execution sequence and exit evidence

| Stage | Work / owner | Exit evidence |
|---|---|---|
| R0: inventory | Codex + Frank, read-only account audit; confirm available iPhone/Android test targets and spending cap | Existing project/store/signing/variables/channel inventory, named gaps, no secret values |
| R1: workstation | Frank performs Mac steps; Codex verifies after return | Xcode opens, simulator boots; Node/npm recorded; Android target working or explicit cloud/device fallback |
| R2: config restoration | Muse app config PR; Frank approved console/files/credentials setup | Resolved per-env configs, isolation checks, UUID correction, file path wiring, valid signing; native-sensitive changes tested |
| R3: first live app | Owner-approved cloud dev builds, then Metro; preview builds | Cold launch, login/profile/read/Tried/signout on both platforms with disposable data; build IDs and exact versions |
| R4: reliability | Muse smoke repair PR; Codex review/run coordination | Both Maestro platforms pass; signed-device push/auth/link proofs; Sentry event/symbol evidence; P0.7 hold closed |
| R5: release rehearsal | Codex + Frank; coordinated backend/web prerequisites | Store-track production candidate, preview OTA/rollback rehearsal, privacy/support/deletion and backup gates complete |
| R6: controlled relaunch | Frank approves exact candidate and rollout | Store/update IDs, cohort/observation plan, monitoring and recovery owner recorded |

R0 and R1 can proceed while P0.8/P0.9 implementation continues. R2 must reconcile
with their final source/config; do not overwrite concurrent auth changes. First
successful builds should happen early, not wait until visual design is finished.

At each stage, update this plan plus the app's environment, CI and monitoring
runbooks with actual commit/run evidence. Record approved durable choices in
`decisions/` and `TECHNICAL_DECISIONS.md`; proposals here are not silently accepted.
**Next action:** Frank's backup/OS–Xcode compatibility check in parallel with a
read-only Expo/store account inventory. Then prepare the R2 configuration PR.


## Release-readiness reconciliation — 2026-12-10

The current release decision and operator steps are in [IOS_APP_STORE_RELEASE_RUNBOOK.md](IOS_APP_STORE_RELEASE_RUNBOOK.md). That dated runbook supersedes earlier source snapshots in this plan and records current remote SHAs, the EAS failure’s first actionable error, environment leakage, Firebase receipts, Apple account access limits, and separate release approvals. Keep the mobile project on Node 24.22.1/npm 10.9.4; propose an explicit EAS `node` profile pin rather than changing the project toolchain. Apple’s current upload floor requires Xcode 26+/iOS 26 SDK. No build, upload, deployment, production settings change, or OTA was performed. The current calls are no-go for signed build, TestFlight upload, and public release until the runbook gates have evidence.
