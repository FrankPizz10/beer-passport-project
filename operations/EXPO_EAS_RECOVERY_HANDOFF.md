# Expo/EAS planning handoff — 2026-12-04

## Objective worked on

Plan restoration of development, native testing and controlled releases.

## Changes actually made

Authored EXPO_EAS_RECOVERY_PLAN.md and issue 013; linked current state, roadmap,
architecture, README and research index. Documentation only.

## Repositories, branches, and commits involved

`beer-passport-project`, branch `docs/expo-eas-recovery-plan`. See this branch's
commit/PR for final identifiers. Mobile source inspected at `ade1e4a`; prior green
CI evidence is linked in the plan.

## Tests and results

Read-only Mac tools/source checks and Computer launch attempt: Xcode 16.0 launch
incompatible with macOS 26.5.2; simulator readiness unverified. Documentation diff
and relative-link checks performed before push. No native build, device test,
EAS configuration, submission or update performed.

## Decisions made

Frank will handle Mac updates. Cloud build/local Metro/self-contained Maestro
and release automation choices remain proposals for review, not accepted decisions.

## Outstanding issues and risks

Cloud accounts, signing, test services, secrets, native launch, push/auth/links,
Maestro and store/OTA readiness require evidence. See plan R0–R6.

## Next recommended action

Frank's OS/Xcode compatibility and backup steps, alongside read-only account
inventory; then prepare the R2 app configuration PR with Muse.


## Handoff update — 2026-12-10

Read the [current iOS App Store release runbook](IOS_APP_STORE_RELEASE_RUNBOOK.md) before acting; it supersedes the 2026-12-04 source/account snapshots above. Current mobile remote SHA is `349950abbbe7ccb77fd79a4f4f5212cdbd83717f`; project Node remains 24.22.1/npm 10.9.4. The reviewed EAS build’s first actionable error is missing `GoogleService-Info.plist`; its worker used Node 20.19.4. Development and preview currently resolve to production API/Firebase targets. Firebase Functions and Firestore deployment receipts are recorded in the runbook. Current deployed API revision/migration state and ASC credentials/record remain pending. No tests/builds/uploads/deployments/settings changes were performed. Frank separately approves each production operation and merges PRs.
