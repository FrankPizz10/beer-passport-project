# Heritage 2.0 integration baseline

R0 · GitHub and Drive checked 2026-12-29. This is a development baseline, not a release approval. The [implementation plan](Heritage_2.0_Implementation_Plan.md) owns scope; the [backlog](../../LAUNCH_BACKLOG.md) owns status. PR checks apply to the cited heads, not automatically to release branches or production.

## Deferred native QA

The [mobile verification policy](../../docs/ENGINEERING_WORKFLOW.md#mobile-verification-policy) governs acceptance timing. Track outstanding iPhone 17e, maximum dynamic text and comprehensive native accessibility checks at the relevant epic close or D8. Record the affected screens, reason, planned milestone and eventual evidence here as checks are scheduled and completed. Deferred checks are not failed implementation requirements. Android native testing is out of scope.

## Integration heads

| Repository | Integration evidence | Boundary |
|---|---|---|
| Hub | [main](https://github.com/FrankPizz10/beer-passport-project/commits/main) `04266a0cf59c5d50a90c620643f85b530c065d14`; #56/#57 merged | R0 starts on local `docs/heritage-next-designs` at main with uncommitted approved planning edits; no remote branch found. #38/#44 remain open historical evidence, no checks. |
| Mobile | [release/2.0](https://github.com/FrankPizz10/beer-passport/commits/release/2.0) `1e4e71702ff51b3b4b12c94578762010fbf7028c`; #100–104 merged | [#105](https://github.com/FrankPizz10/beer-passport/pull/105) open at `c52b7404df4026abdd2d596fb4338854916df393`, one commit ahead; merge is Frank's decision. |
| Server | [release/2.0](https://github.com/FrankPizz10/beer-passport-server/commits/release/2.0) `ef2997f1e6a0d9d415144fa3cf8b010c9c82d940`; [staging/2.0](https://github.com/FrankPizz10/beer-passport-server/commits/staging/2.0) `0315f0c3922e2c469e9c913a4d7296be96032863` | Staging ahead 6, behind 0. #82 and #86 merged to staging, not release. [#87](https://github.com/FrankPizz10/beer-passport-server/pull/87) open at `458cff30e8259f9d1b74ad564659654231003717` against staging. |
| Admin | [master](https://github.com/FrankPizz10/beer-passport-admin/commits/master) `87c29e7621ebc23c257e9b9255d95761911a24f5`; [staging/2.0](https://github.com/FrankPizz10/beer-passport-admin/commits/staging/2.0) `ac3e2c136af512f3189f5008a90bf362656f6335` | Staging ahead 5, behind 0. #70 scanner merged to master; #71/#75 mirrors merged to staging. #46 backup PR remains open outside Heritage. |

## Acceptance and dispatch

| Task | State | Evidence / remaining gate |
|---|---|---|
| D2a / D2b | Merged; automated green | [#100](https://github.com/FrankPizz10/beer-passport/pull/100), [#101](https://github.com/FrankPizz10/beer-passport/pull/101); comprehensive native large text and compact coverage remains deferred to epic close or D8. Verify keyboard and offline behavior on affected screens when relevant; retain automated assertions. |
| D3a | Merged | [#102](https://github.com/FrankPizz10/beer-passport/pull/102), CI green; Frank accepts Home visually. Native acceptance was not completed in that PR. |
| D3b | Merged | [#103](https://github.com/FrankPizz10/beer-passport/pull/103), CI green; targeted 18 Pro Max smoke and Day/Night screenshots, compact/Android deferred. |
| D3c | Merged | [#104](https://github.com/FrankPizz10/beer-passport/pull/104), CI green; 226 Jest tests and reported 18 Pro Max Day/Night. |
| D3d | Open implementation | [#105](https://github.com/FrankPizz10/beer-passport/pull/105), [CI](https://github.com/FrankPizz10/beer-passport/actions/runs/52473631355) five jobs passed; 229 Jest tests and 18 Pro Max Day/Night reported. Unread/request native visuals lack populated fixtures. |
| D3e | Next mobile assignment after #105 merges | Login; approved LG-01–03, reuse HERO-01/UI-01 and official provider marks. Preserve auth/recovery/registration and keyboard behavior. |
| D3f | Blocked by D3e dispatch order | Beer Detail and mark-tried; BD-01–05, shared beer artwork slot, server-confirmed actions. |
| D3g | Blocked by D3f | Collections; reuse assets, preserve catalog/personal progress and completed stamps. |
| D3h | Blocked by D3g | Friends/Search/Profiles; SO-01, privacy and follow states; existing avatars until D7. |
| D3i | Blocked by D3h | Account/onboarding; AC-01–05, auth and privacy; curated selection/clear only with D7. |
| D3j | Blocked by D3i | Brewery/Category; reuse artwork and shared beer rows, preserve filters and navigation. |
| D3k | Blocked by D3j | Shared states; SS-01–03, retain prior data, accessible retry and confirmations. |
| D4a / D4b | Merged to staging | [Server #82](https://github.com/FrankPizz10/beer-passport-server/pull/82), [admin #71](https://github.com/FrankPizz10/beer-passport-admin/pull/71); server first. Schema and migration tests passed; release integration remains separate. |
| D4c.1 / D4c.2 | Merged to staging | [Server #86](https://github.com/FrankPizz10/beer-passport-server/pull/86), [admin #75](https://github.com/FrankPizz10/beer-passport-admin/pull/75); 13 stable IDs, nullable selection and mirror, no ingestion or picker endpoints. |
| D5a storage | Open implementation; independent of mobile | [Server #87](https://github.com/FrankPizz10/beer-passport-server/pull/87) green CI; reported isolated RustFS persistence, signing, CORS and integrity checks. Local adapter only; Frank reviews merge into staging. |
| D5 ingestion | Blocked on storage integration | Admin can prepare reviewed manifests and extend scanner validation using #70 and the mirrored staging schema; verify hashes, rights, fitted derivatives and local previews. No publication or production bucket implied. |
| D5b | Blocked on ingestion | Admin review/preview/publish/retire/rollback, role and audit checks, browser acceptance. |
| D6 | Blocked on D5/D5b | Server resolver and transactional assignments plus admin composition previews; calibrate visual values against approved references and deterministic fixtures. |
| D7 | Blocked on D6 | Mobile dynamic resolver and curated avatar select/clear; withdrawn selection remains stored, display default, never expose withdrawn art. |
| H1 | Merged | [#115](https://github.com/FrankPizz10/beer-passport/pull/115) corrected shared action boundaries, text pairings and failure appearances. Local full mobile checks and iPhone 18 Pro Max Home/Category verifier passed. [Exact-head CI](https://github.com/FrankPizz10/beer-passport/actions/runs/52925031054) passed all five jobs. Compact verification was carried into H2. |
| H2 | Merged | [#116](https://github.com/FrankPizz10/beer-passport/pull/116) improves touch targets and adaptive layouts. Local full mobile checks passed with 337 Jest tests. iPhone 18 Pro Max and 17e passed Day/Night at standard, large and maximum text for Beer Detail, Discover and Passport. Profile, Account, dialogs and auth were checked separately. [Native evidence](https://github.com/FrankPizz10/beer-passport/blob/dda666bfde881e9b9e6d6bd80c340ca84e9416c1/docs/heritage-h2.md). [Exact-head CI](https://github.com/FrankPizz10/beer-passport/actions/runs/52941791809) passed all five jobs. VoiceOver listening and comprehensive accessibility remain at D8. |
| H3 | Mobile PR in review | [#117](https://github.com/FrankPizz10/beer-passport/pull/117) consolidates Heritage typography and action feedback. Local full mobile checks passed with 339 Jest tests. iPhone 18 Pro Max Day/Night comparisons cover seven surfaces; enlarged Home, Account and confirmation were checked. Existing Heritage and authenticated smoke flows passed in 23s and 13s. Standard dialog baseline capture remains incomplete. The testing audit and prioritized follow-up are in [the H3 report](https://github.com/FrankPizz10/beer-passport/blob/5b086ac147a6c56314a243202ce6d705761a0aac/docs/heritage-h3.md). [Exact-head CI](https://github.com/FrankPizz10/beer-passport/actions/runs/53276584845) passed. |
| D8 | Blocked on D1–D7 | Integrated QA and release evidence. Prioritize iPhone 18 Pro Max standard-text Day/Night and affected-screen function. Complete remaining iPhone 17e, maximum dynamic text and comprehensive native accessibility coverage; Android native QA is out of scope. |
| A1–A3.3 | Merged scoped workflow code | [Workflow](../../docs/ENGINEERING_WORKFLOW.md): doctor, guarded Metro reuse, resumable verifier, bp and owned services. Live service reuse remains scenario dependent; no measured savings claimed. |
| A4 / A5 | Blocked on D8 | [A4](../../issues/015-api-contracts.md) API contracts then [A5](../../issues/016-prisma-releases.md) coordinated Prisma releases; preserve compatibility and separate generated clients. |

D2c is an acceptance umbrella covered by D3d/e/h/i, not a duplicate PR. D3f–k technical dependencies remain in the plan; the table follows Frank's approved dispatch order. Exactly one next mobile recommendation: **D3e after #105 merges**. No app implementation or deployment is authorized by R0.

## CI evidence

Mobile #100–105 reported all five jobs successful (lint/format/types/Expo, Node scenarios, Jest, dependency audit, secret scan). [#100 run](https://github.com/FrankPizz10/beer-passport/actions/runs/52450739292), [#101 run](https://github.com/FrankPizz10/beer-passport/actions/runs/52453643666), [#103 run](https://github.com/FrankPizz10/beer-passport/actions/runs/52464934406), [#105 run](https://github.com/FrankPizz10/beer-passport/actions/runs/52473631355).

Server #82/#86 PR rollups were empty; staging does not automatically run CI. Manual exact-head [#82 run](https://github.com/FrankPizz10/beer-passport-server/actions/runs/52458961670) and [#86 run](https://github.com/FrankPizz10/beer-passport-server/actions/runs/52468429847) passed build/test and migration rehearsal. [#87 CI](https://github.com/FrankPizz10/beer-passport-server/actions/runs/52473781967) passed changes, migration rehearsal, build/test and artwork-storage checks. Server full local bp check stopped at 18 pre-existing lint errors in untouched files; changed-file lint and separate build/tests passed as reported in the PRs.

Admin [#71 CI](https://github.com/FrankPizz10/beer-passport-admin/actions/runs/52465312786) and [#75 CI](https://github.com/FrankPizz10/beer-passport-admin/actions/runs/52470377639) passed API and image scan; client and deployment skipped. #75 reports local client checks, schema parity and API tests passed. These checks do not establish publication, production grants or deployed migrations.

## Artwork evidence and independent work

Drive folder listings and handoff text were accessible for D3e–k; source links and asset IDs are in the [design standard](Heritage_Flat_Duotone_Design_Standard.md). Reuse [UI icons](https://drive.google.com/drive/folders/1PjcP09vyZr5pX7FiVjGDL5hy2qZrZFD8), [hero/visas](https://drive.google.com/drive/folders/1xXkzjny0lngpT9rQ8xgZDCi_w8ROQzbq) and [avatars](https://drive.google.com/drive/folders/1wzqdXY8XaP-1bagu2RghfzxwTuFKMDhK). Collections and Brewery/Category have handoffs and manifests but no new PNG masters by design. Validate downloaded master hashes and provenance at integration; R0 verified reference accessibility, not image bytes. Avatar bounds and fitting remain as approved in ART-07.

Beer slots resolve approved product art → owned style/category art → bundled AV-10; glass and scene resolve independently. Completed collections use Passport stamps, with generic VISA-01 until designated art exists. Progress, earned badges and privacy remain server-owned. Four tabs: Home, Discover, Updates, Passport. No duplicate design work.

Server #87 storage review and admin manifest preparation can proceed independently of mobile. Admin ingestion must consume the settled storage interface and canonical staging schema; reuse #70 and #71/#75, keep server migrations authoritative. No new cloud resources, grants, costs or production activation are authorized. Merge-to-release coordination and migration compatibility require separate review.


## R0 session handoff

- Objective: reconcile the Heritage development baseline and dispatch order.
- Changes: hub planning documents and this evidence record on `docs/heritage-next-designs`; no sibling changes. The PR carries the commit and final documentation check report.
- Verification: focused Markdown link, task sequence and status consistency checks plus `git diff --check`; application suites and native checks were not run for this documentation task.
- Decisions: preserve approved design and product requirements; recommend D3e only after #105 merges. No production or merge authority exercised.
- Outstanding: #105 and #87 review, staging-to-release integration, D5–D8 and A4/A5; deferred native acceptance remains open.
- Execution: no services, simulators, Maestro sessions or native builds started; **0 native rebuilds**. Four scoped read-only GitHub elevation requests succeeded after one sandbox network denial; no manual approval interaction was observed. Token usage was unavailable.
- Next action: Frank reviews #105; then assign D3e. Reuse `bp`, pinned runtimes, compatible services and native builds for implementation.
