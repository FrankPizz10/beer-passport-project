# 013 — Restore Expo/EAS development and release delivery

Status: open, 2026-12-04. Planning authorized; execution gates remain separate.

## Objective and problem statement

Restore a reproducible development, native testing and release path for the existing
app. The canonical implementation brief is the [recovery plan](../operations/EXPO_EAS_RECOVERY_PLAN.md).

## Evidence and current behavior

The plan records source commit `ade1e4a`, Computer's Xcode incompatibility error,
CLI tool observations, existing EAS profiles and held Maestro work. It explicitly
separates unverified cloud credentials/configuration from committed source facts.

## Scope and non-goals

R0–R6 cover workstation repair, EAS/config restoration, both-platform launch,
Maestro, monitoring and controlled delivery. This documentation PR performs no
system updates, provisioning, credential changes or deployments.

## Affected repositories

- `beer-passport`: configuration/profile/runbook/test changes through app PRs.
- `beer-passport-project`: plan, evidence and implementation tracking.
- Server, admin, companion web and cloud-functions repos: isolated test services,
  compatible auth/API, push, public pages/association files and readiness evidence
  through separately scoped work where needed.

## Dependencies and risks

Frank handles OS/Xcode updates. Verify existing EAS/store/signing access and costs,
non-production API/Firebase isolation, P0.8 architecture changes and P0.9 auth work.
Shared application identifiers mean preview/dev may replace production installs.

## Proposed approach

Follow the plan's R0–R6 sequence and profile/environment matrix. Codex coordinates,
Muse implements focused PRs, Frank controls settings/credentials/releases and merges.

## Acceptance criteria

- [ ] Toolchain recorded; local simulator or documented cloud/device fallback works.
- [ ] Existing identity/signing preserved and environment/file-variable mapping verified.
- [ ] Development and preview launches pass on both platforms with isolated data.
- [ ] Both Maestro platforms use runnable artifacts and record app-surface evidence.
- [ ] Signed-device auth, links, push and scrubbed/symbolicated monitoring verified.
- [ ] Store candidate, compatible OTA/rollback rehearsal and recovery records exist.
- [ ] Owner-approved rollout clears backend/data/privacy/store prerequisites.

## Test plan

Repository-wide checks including legacy source, all node/Jest suites, native builds,
Maestro, signed-device scenarios and preview update/rollback rehearsal per the plan.
In this documentation session: read-only source/Mac inspection and documentation
validation only; no native builds, live environment checks or release tests.

## Documentation updates

Keep the recovery plan, current state and app environment/monitoring/CI runbooks
synchronized with actual commit/run evidence. Record only owner-approved durable
decisions in decisions/ and TECHNICAL_DECISIONS.md. Keep proposed choices identified.


## Release readiness update — 2026-12-10

The current evidence and operator checklist are in [the iOS App Store release runbook](../operations/IOS_APP_STORE_RELEASE_RUNBOOK.md). The mobile project remains pinned to Node 24.22.1/npm 10.9.4; configure EAS to match it. The reviewed build failed before compilation because EAS lacked the configured iOS Firebase plist, and used Node 20.19.4. Dev/preview currently resolve to production API/Firebase targets. No clean-candidate tests, successful signed artifact, App Store Connect access evidence, or current server deployment/migration mapping is available. Planning/read-only only: no build, upload, production settings change, deploy, or OTA. Separate Frank approvals remain required.
