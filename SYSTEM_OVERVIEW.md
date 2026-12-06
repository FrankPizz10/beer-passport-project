# BeerPassport System Overview

**Last verified: 2026-12-06.** This document is the cross-project view of
BeerPassport: what each repository owns, how the system fits together, how
each application is released, and what is working, inactive, broken, or
unknown. It reconciles the repositories against a read-only AWS inventory
and SSM inspection performed on 2026-12-06 (account `149290600858`,
`us-east-1`) and against live-site checks the same day.

Status language used throughout, and in the status matrix:

- **Working at inspection** — directly checked and successful at the
  snapshot time (2026-12-06 unless a different date is stated).
- **Implemented** — present in current source/config, not necessarily
  deployed or operational.
- **Configured but inactive** — infrastructure/config exists, but the
  observed state shows it is not currently serving.
- **Broken** — a reproducible failure with evidence and impact.
- **Unknown / needs verification** — insufficient evidence or conflicting
  sources.

Where sources disagree, the disagreement is stated and the more
authoritative source is identified. Production claims below rest on the
2026-12-06 AWS snapshot and repo evidence, not on the older plans in
Drive, which describe intentions from October–November 2026. The
consolidated status matrix is in §10.

---

## 1. Repositories and ownership

| Repository | Owns | Integration branch | Notes |
|---|---|---|---|
| `beer-passport` | Mobile app (React Native / Expo) | `release/2.0` | `main` is the preserved V1 baseline (last merged 2024-11-24). All V2 work (P0.1–P0.11) is on `release/2.0`. |
| `beer-passport-server` | User-facing API (Express + TypeScript + Prisma) | `release/2.0` | `master` is the legacy MySQL-era line and is **not** deployed; its schema, Dockerfile, and CI describe the old system. Document and deploy production only from `release/2.0`. |
| `beer-passport-admin` | Admin web app (React CRA) + admin API (Express, `server/`) | `master` | Hosts the catalog discovery/review pipeline and the GA4 analytics dashboard. |
| `beer-passport-project` | This hub: cross-project docs, decisions, runbooks | `main` | Canonical cross-project record (TD-4). Drive documents are archival (see §9). |
| `beer-passport-web` | Small companion website (association files, support/deletion pages, share landings) | — | Referenced by the mobile repo's `docs/deep-links.md`; not re-audited in this pass. |
| `beerpassport-cloud-functions` | Legacy Firebase Cloud Functions (e.g. `addAdminRole`) | — | Legacy; current state not verified in this pass (see status matrix). |

Dependencies between repositories:

- Mobile app → app server API (`beer-passport-server`, `release/2.0`
  contract) and Firebase (Auth, Remote Config, Analytics).
- Admin frontend → admin API (same repo, `server/`).
- Admin API → the production Postgres database (multiple least-privilege
  roles), the GA4 Data API, and S3 (discovery image import).
- App server releases are coordinated from the **admin** repo: its
  `Coordinated production release` workflow consumes the server repo's
  attested migration and app images (see §5).
- The discovery pipeline's catalog import lands in the same production
  Postgres the app server reads.

## 2. Production architecture (verified shape)

Production is a **single Lightsail instance** (`beerpassport-prod`,
hosting decision TD-9 / `decisions/001-hosting-lightsail.md`) running
Docker behind Caddy. This reconciles two evidence sets that look
contradictory at first sight:

- The 2026-12-06 AWS inventory found the live host as an SSM
  **ManagedInstance** (`mi-0147f678dbd16e53e`) that does **not** appear in
  the EC2 instance inventory. Lightsail instances register with SSM as
  managed nodes and are not EC2 instances, which explains the inventory
  shape.
- Repo evidence names the host as Lightsail throughout: the server
  release runbook requires a Lightsail snapshot of `beerpassport-prod`
  before every coordinated release
  (`beer-passport-server` `release/2.0`:
  `docs/migration-release-runbook.md`); the admin coordinated-release
  workflow verifies that snapshot's origin and that
  `api.beer-passport.com` resolves to the host; the admin CI/CD runbook
  describes the Lightsail pull path (`beer-passport-admin`:
  `docs/ci-cd/RUNBOOK.md`).

The CTO can close the residual uncertainty in the Lightsail console
(instance name vs. the SSM node ID); every other source agrees.

On the host (2026-12-06 SSM inspection):

- Caddy (`caddy:2`, up ~13 days) terminates HTTPS on 80/443 and routes
  `api.beer-passport.com` → `127.0.0.1:3000` and
  `admin-api.beer-passport.com` → `127.0.0.1:4100`. App ports are bound
  to localhost only.
- `beerpassport-server` — the user-facing API, from ECR image
  `beerpassport-server-api` (digest beginning `67c94d01e145…`), up ~20
  hours at inspection. Local and Caddy-routed checks of `/health` and
  `/` returned HTTP 200. The `/health` route exists in source
  (`beer-passport-server` `release/2.0`: `src/index.ts`).
- `beerpassport-admin-api` — the admin API, from ECR image
  `beerpassport-admin-api` (digest beginning `1362c931cef2…`), up ~3
  days, reported healthy. Its real health route is
  `GET /admin-api/v1/health` → `{ok:true}`
  (`beer-passport-admin`: `server/src/app.ts`), which the container
  HEALTHCHECK uses. The snapshot's root-path checks (`/health`, `/`)
  returned 404 because those paths are not routes on this API; that is
  expected behaviour, not downtime.
- `beerpassport-postgres-1` — Postgres, reported healthy,
  `pg_isready` accepting connections. Its data directory is on a
  separate 16 GiB device mounted at `/srv/beerpassport/postgres`.
- Restart policies: `unless-stopped` (server, admin API, Caddy),
  `on-failure` (Postgres).
- Capacity observation: the host reports ~909 MiB total memory with
  ~243 MiB available at inspection and **no swap**; root disk 38 GiB,
  51% used. This is a capacity risk worth CTO attention, not evidence
  of an incident.
- **No EFS mount was visible on the host.** The production database is
  the on-host Postgres, not EFS and not RDS (no RDS instances exist in
  the account inventory).

### 2.1 Architecture diagram

```mermaid
flowchart TB
    user["End user<br/>(V1 app in the field;<br/>V2 not yet released)"]
    adminuser["Admin / CTO"]

    subgraph clients["Clients"]
        mobile["Mobile app<br/>beer-passport (Expo / RN)<br/>release/2.0 = V2, main = V1"]
        adminweb["Admin frontend<br/>beer-passport-admin (React CRA)"]
        web["Companion website<br/>beer-passport-web"]
    end

    subgraph netlify["Netlify"]
        adminhost["admin.beer-passport.com<br/>(admin frontend)"]
        webhost["web.beer-passport.com<br/>(association files, pages)"]
    end

    subgraph firebase["Firebase / Google (project beerpassport-b31d8)"]
        fauth["Firebase Auth<br/>(mobile + admin sign-in)"]
        frc["Remote Config<br/>(version gate policy)"]
        ga4["Analytics / GA4<br/>(mobile events, Data API)"]
        fcm["Cloud Messaging<br/>(push)"]
        firestore["Firestore + Cloud Functions<br/>(legacy, unverified)"]
    end

    subgraph aws["AWS account 149290600858, us-east-1"]
        subgraph host["Lightsail instance beerpassport-prod<br/>(SSM managed node, Docker)"]
            caddy["Caddy :80/:443"]
            apiserver["beerpassport-server<br/>ECR beerpassport-server-api<br/>127.0.0.1:3000"]
            adminapi["beerpassport-admin-api<br/>ECR beerpassport-admin-api<br/>127.0.0.1:4100"]
            pg[("Postgres<br/>data on 16 GiB volume<br/>/srv/beerpassport/postgres")]
        end
        ecr["ECR: server-api, admin-api,<br/>server-migrations (immutable, attested)"]
        s3img["S3 beerpassport-beverage-images<br/>(discovery image import)"]
        s3bak["S3 beerpassport-prod-db-backups"]
        secrets["Secrets Manager<br/>prod/beerpassport/*"]
        r53["Route 53: beer-passport.com"]
    end

    sentry["Sentry<br/>(mobile + server error reporting)"]

    user --> mobile
    adminuser --> adminweb
    mobile -->|HTTPS + Firebase ID token| caddy
    adminweb --> adminhost
    adminhost -->|HTTPS + Firebase ID token| caddy
    web --> webhost
    webhost -.->|deep-link association| mobile
    caddy -->|api.beer-passport.com| apiserver
    caddy -->|admin-api.beer-passport.com| adminapi
    apiserver --> pg
    adminapi --> pg
    mobile --> fauth
    adminweb --> fauth
    apiserver -->|verify ID tokens| fauth
    adminapi -->|verify ID tokens| fauth
    mobile --> frc
    mobile --> ga4
    adminapi -->|GA4 Data API, aggregates only| ga4
    mobile -.-> fcm
    apiserver --> sentry
    mobile --> sentry
    host -.->|runtime env / secrets| secrets
    adminapi -->|approved image import| s3img
    r53 --> caddy
    ecr -.->|images pulled at deploy| host
```

Dashed lines are indirect or lifecycle relationships, not request paths.

## 3. System boundaries and responsibilities

- **Identity.** Firebase Auth is the only identity provider. Mobile
  sign-in: email/password plus native Google and Apple (P0.9, mobile
  `docs/auth-and-account-deletion.md`). Admin sign-in: email/password,
  Google, Apple via Firebase web SDK (`beer-passport-admin`:
  `docs/ADMIN_SOCIAL_SIGN_IN.md`). Both APIs verify Firebase ID tokens
  server-side; **server-side authorization is the security boundary**
  (TD-3). The app server additionally gates a legacy `/secure/api/*`
  surface with database API keys (retirement proposed in
  `issues/012-request-abuse-and-legacy-api-retirement.md`).
- **Admin authorization** is database-backed, not claim-based: owner =
  the configured `ADMIN_OWNER_UID`, admins = rows in
  `admin_access_grants` (`beer-passport-admin`: `server/src/adminAccess.ts`,
  `docs/ADMIN_ACCESS_ROLLOUT.md`). A Firebase claim alone never grants
  access.
- **Data.** One production Postgres on the host. The app server uses a
  dedicated least-privilege runtime role
  (`beer-passport-server` `release/2.0`:
  `docs/server-runtime-database-role.md`); the admin API uses separate
  read/write roles per surface (viewer, catalog write, discovery
  write, admin-access write — see admin `server/.env.example`, names
  only). Catalog and user data share the database; discovery staging
  lives in separate `discovery_*` tables (decision 006).
- **Analytics.** Mobile collects a closed, non-identifying event
  taxonomy via Firebase Analytics (P0.11; mobile `docs/analytics.md`).
  The admin dashboard reads aggregates back through the GA4 Data API
  from the admin API — never from the browser — using the API's
  existing Firebase service-account credential
  (`beer-passport-admin`: `docs/ANALYTICS.md`). No user IDs, no free
  text, no advertising ID.
- **Error reporting.** Sentry for mobile (P0.6; project
  `frank-pizzella/beer-passport-mobile` exists; DSN not yet wired into
  EAS environments) and for the app server (with URL/context scrubbing,
  `release/2.0` PR #75).
- **Storage.** Beverage images: S3 bucket
  `beerpassport-beverage-images-149290600858` receives approved
  discovery imports. Database backups bucket:
  `beerpassport-prod-db-backups-65202f338aea` (existence verified;
  contents/restorability not verified — see matrix).
- **Push.** Firebase Cloud Messaging tokens are stored on user rows;
  the server sends notifications via Firebase Admin
  (`beer-passport-server`: `src/Notifications/`).

## 4. Environments

- **Production** — the Lightsail host above; Netlify for the admin
  frontend and companion website; Firebase production project
  `beerpassport-b31d8`.
- **Preview / development (mobile)** — EAS profiles exist in
  `eas.json` (development / preview / production) but **EAS is not
  restored**: no EAS builds or OTA updates have run for V2 (mobile
  README § Known blockers; hub `issues/013-expo-eas-restoration.md`).
- **Local** — disposable Postgres rehearsals (hub `db/`), Firebase
  Auth emulator support in both apps, admin local seed
  (`beer-passport-admin`: `server/README.md`).
- There is **no staging environment** for the server or admin API;
  production releases rely on CI's disposable-Postgres integration
  tests, image attestation, and the pre-release Lightsail snapshot
  gate (§5).

## 5. Release paths (verified from workflows and runbooks)

### 5.1 App server (`beer-passport-server`, `release/2.0`)

1. PR → CI (`ci.yml`: lint, build, Jest) → merge to `release/2.0`.
2. Push to `release/2.0` triggers **Publish reviewed server application
   image**: verifies the exact SHA, builds `Dockerfile`, pushes an
   immutable, attested image to ECR `beerpassport-server-api` via OIDC
   (no long-lived AWS keys).
3. Database migrations publish separately: **Publish reviewed migration
   image** is a manual dispatch against `release/2.0` with the reviewed
   SHA, producing the attested ECR `beerpassport-server-migrations`
   image.
4. Production rollout is the **Coordinated production release**
   workflow in `beer-passport-admin` (manual dispatch; protected
   `production` environment approval). Inputs: backend commit,
   migration digest, server digest, and a Lightsail snapshot of
   `beerpassport-prod` that must be available and < 24 hours old. It
   verifies both images' attestations, then runs SSM documents in
   order (runtime sync/check → migrate → runtime role → deploy server)
   and verifies public routes.
   Source: `beer-passport-server` `docs/migration-release-runbook.md`;
   `beer-passport-admin` `.github/workflows/coordinated-release.yml`.
   Note: the admin repo's `docs/ci-cd/COORDINATED_RELEASE.md` states
   this path is gated by `BP_COORDINATED_RELEASE_ENABLED` and was
   documented as not yet enabled; its current enablement state is
   **Unknown / needs verification** (CTO can read the repo variable).
5. The admin API container is **not** deployed by the coordinated
   release; see §5.2.

### 5.2 Admin (frontend + API)

- **Admin API:** admin repo CI has a deploy job (push to `master`,
  gated by `BP_AUTO_DEPLOY_ENABLED`) that builds or reuses the
  immutable ECR image for the commit and deploys it via SSM document
  `BeerPassportDeployAdmin` v2 (`beer-passport-admin`:
  `.github/workflows/ci.yml`, `docs/ci-cd/RUNBOOK.md`). A manual
  **Publish attested admin image** workflow also exists.
- **Admin frontend:** Netlify publishes `master` through its own Git
  integration, independently of GitHub Actions. The admin CI/CD runbook
  warns explicitly: “Netlify currently publishes master independently
  and can outrun the API.” That is exactly the failure behind the
  broken analytics endpoint in §7.
- **Legacy path:** the root `package.json` `deploy` script (S3 sync to
  `beerpassportadmin` + CloudFront invalidation for distribution
  `E2PPA2RPT75J9Q`) is a leftover manual fallback. No workflow or
  runbook invokes it. The CloudFront distribution still exists and is
  enabled in AWS, but it is not the current publish path.

### 5.3 Mobile

- PR → CI on `release/2.0` (checks, node suites, Jest, audit,
  gitleaks) → merge. **There is no build/submit/update automation in
  the repo.** EAS build profiles and channels are configured in
  `eas.json`, but EAS restoration (Expo account/environments,
  credentials, signing, a working Mac/Xcode for device evidence) is
  outstanding work owned by the CTO (`issues/013`). Store submission
  and OTA are manual, approval-gated steps; nothing has shipped from
  the V2 line.

### 5.4 CI/CD diagram

```mermaid
flowchart LR
    subgraph mobile_repo["beer-passport"]
        mpr["PR → CI checks/suites/Jest"] --> mmerge["merge to release/2.0"]
        mmerge -.->|EAS not restored| eas["EAS build / submit / OTA<br/>(manual, CTO)"]
    end
    subgraph server_repo["beer-passport-server"]
        spr["PR → CI"] --> smerge["merge to release/2.0"]
        smerge --> simg["Publish reviewed server image<br/>(OIDC → ECR, immutable + attested)"]
        smerge --> smig["Publish migration image<br/>(manual dispatch, reviewed SHA)"]
    end
    subgraph admin_repo["beer-passport-admin"]
        apr["PR → CI (client, server,<br/>disposable-PG integration, Trivy)"] --> amerge["merge to master"]
        amerge --> aimg["CI deploy job (gated)<br/>ECR beerpassport-admin-api"]
        aimg --> assm["SSM BeerPassportDeployAdmin v2"]
        amerge --> netlify["Netlify publishes frontend<br/>(independent of Actions)"]
    end
    simg --> coord["Coordinated production release<br/>(admin repo, manual dispatch +<br/>production approval + snapshot gate)"]
    smig --> coord
    coord --> ssm2["SSM documents on host<br/>(migrate → deploy server)"]
    ssm2 --> host2["Lightsail host<br/>beerpassport-prod"]
    assm --> host2
    netlify --> adminsite["admin.beer-passport.com"]
```

## 6. AWS resources (2026-12-06 snapshot)

```mermaid
flowchart TB
    subgraph aws2["AWS 149290600858 / us-east-1"]
        subgraph live["LIVE — verified at inspection"]
            lh["Lightsail instance beerpassport-prod<br/>(SSM managed node mi-0147f678dbd16e53e)<br/>Ubuntu 24.04, Docker + Caddy<br/>~909 MiB RAM, no swap"]
            vol["16 GiB volume<br/>/srv/beerpassport/postgres"]
            lh --- vol
            ecr2["ECR: beerpassport-server-api,<br/>beerpassport-admin-api,<br/>beerpassport-server-migrations"]
            sm["Secrets Manager<br/>prod/beerpassport/backend-2026,<br/>discovery-loader, admin-viewer, server"]
            ct["CloudTrail beerpassport-production<br/>(enabled, delivering)"]
            r53b["Route 53 zone beer-passport.com"]
            s3b["S3: beverage-images (in use),<br/>prod-db-backups (unverified contents),<br/>cloudtrail logs"]
        end
        subgraph inactive["CONFIGURED BUT INACTIVE / LEGACY"]
            ecs["ECS cluster beer-passport-cluster<br/>Fargate service beer-passport-app-service<br/>desired 0 / running 0"]
            tg["Target group beer-passport-tg-1<br/>(no load balancer exists)"]
            efs["EFS fs-09de5e0a09bc3ddff 'mysql-efs2'<br/>available, mostly Archive class,<br/>NOT mounted on the live host"]
            ec2["EC2 i-024786b1c104948a3<br/>beerpassport-efs-recovery-temp (stopped)"]
            cf["CloudFront E2PPA2RPT75J9Q<br/>origin: beerpassportadmin S3 website<br/>(legacy admin path; Netlify is current)"]
        end
    end
    ecs -.->|stale reference| tg
```

Notes on the inactive set:

- The ECS cluster and its target group are the **pre-relaunch**
  architecture (hub `research/aws-infra-forensics.md` reconstructs it;
  last activity February 2026). The target group references a load
  balancer that no longer exists. This is a stale path needing
  reconciliation or retirement, not a live request path.
- The EFS filesystem `mysql-efs2` holds the recovered legacy MySQL data
  directory (M1 Step 3 verified an isolated restore on 2026-11-22).
  Per decision 003 it stays frozen until the production user-data
  reconciliation closes (§7). It is **not** the production database.
- The stopped EC2 instance is the EFS recovery temp instance from that
  same work; it is distinct from the live host.
- Security groups from the ECS era (`lb-sg`, `ecs-sg`) still exist;
  which active resources they are attached to was not established in
  the snapshot. The live host's effective firewall is the Lightsail
  firewall + localhost bindings + Caddy.

## 7. Known discrepancies and open questions

1. **Admin Analytics endpoint is Broken in production.** The feature
   is implemented and merged on admin `master` (PR #55, merge
   `6d2a298`, 2026-12-05 16:14 ET), and the live Netlify frontend
   contains the page, but the production admin API answers
   `GET /admin-api/v1/admin/analytics/summary` with its unmatched-route
   404 “Resource not found.” (verified in the signed-in browser
   2026-12-06; unauthenticated requests return 401). Root cause: the
   deployed admin API build predates the merge — the admin API
   container at inspection had been running ~3 days, and admin API
   releases failed repeatedly on 2026-12-05 — while Netlify published
   the new frontend independently. The exact running API build is
   unknown. Follow-up: deploy the admin API from current `master`
   through the CI deploy path, then verify the endpoint returns 200
   (or 503 `analytics_not_configured` until the GA4 setup in
   `docs/ANALYTICS.md` is done) and never 404.
2. **M1 Step 5 user-data load is not reconciled.** The hub preflight
   (`db/PRODUCTION_PREFLIGHT.md`, 2026-11-23) states no load was
   approved or performed and expects zero target users, while the live
   admin users page reported 294 users (the expected matched count)
   with 2026-11-23 creation timestamps. The 2026-12-06 snapshot
   confirms a live, accepting Postgres and healthy APIs, but does not
   prove identity continuity. Evidence needed to close: a read-only
   comparison of the seven user-table counts and the manifest
   fingerprints against `db/PRODUCTION_PREFLIGHT.md`, recorded in
   `CURRENT_STATE.md`. Owner: CTO-directed read-only check; do not run
   the `--require-empty` loader.
3. **Coordinated-release enablement.** The workflow and runbook exist;
   the admin doc says the enabling repo variable must stay unset.
   Whether `BP_COORDINATED_RELEASE_ENABLED` is currently set, and
   which path performed the most recent server deploy, is unknown from
   the evidence in this pass. Owner: CTO (GitHub repo variables +
   Actions history).
4. **Google Cloud billing risk (reported).** On 2026-12-05 the CTO
   reported Google Cloud billing past due with the Firebase project at
   risk. This documentation pass could not verify it. If accurate, it
   threatens Firebase Auth, Analytics, and Remote Config. Follow-up:
   CTO verifies billing state for project `beerpassport-b31d8` in the
   Google Cloud Console.
5. **Drive plans vs. reality.** Every AWS-facing Drive plan
   (Cost-First AWS Plan 2026-10-21; Deployment Proposal and Lightsail
   Setup Guide 2026-10-27) describes Lightsail + SSH + Let's Encrypt.
   Reality matches the Lightsail single-host decision (TD-9) and the
   PostgreSQL decision (TD-10), but deployment is SSM/ECR-based with
   Caddy terminating TLS, not the SSH/manual model in the guides. The
   Lightsail Setup Guide is fully superseded: following it today would
   create a second, parallel host. Drive is archival (TD-4); this hub
   is authoritative.
6. **Backup restorability is unproven.** Release gates require a fresh
   Lightsail snapshot, and a backups S3 bucket exists, but no restore
   test of the production database is evidenced after the November
   rehearsals. The MVP plan's nightly off-host logical backup
   (RPO 24h / RTO 4h targets, `operations/PRODUCTION_MVP_PLAN.md`) is
   a plan; whether it runs is unknown.

## 8. Operations

- **Required accounts/access:** GitHub (repo admin + environment
  approvals), AWS (IAM roles via OIDC for publishers; `beerpassport-admin`
  profile for read access), Lightsail console (snapshots), Netlify
  (admin frontend + companion site), Firebase console (Auth providers,
  Remote Config parameters, GA4 property), Expo (EAS restoration),
  Apple Developer + Google Play (store accounts; Play account state
  needs the week-one check in the frontend planning doc), Sentry.
- **Manual release steps that remain:** migration image dispatch
  (reviewed SHA), coordinated-release dispatch + production approval,
  pre-release Lightsail snapshot, admin GA4 setup (property ID,
  service-account Viewer grant, four custom dimensions — see admin
  `docs/ANALYTICS.md`), all mobile store/OTA steps.
- **Secrets management (locations only):** AWS Secrets Manager entries
  `prod/beerpassport/backend-2026`, `prod/beerpassport/discovery-loader`,
  `prod/beerpassport/admin-viewer`, `prod/beerpassport/server`; host
  env files under `/etc/beerpassport/secrets/` (root-only); GitHub
  Actions via OIDC roles and environment secrets; Firebase
  service-account fields delivered by environment, never baked into
  images. Historical note: November 2026 images with a baked `.env`
  were public on Docker Hub and leaked credentials, which were
  rotated; current Dockerfiles in both server lines explicitly
  exclude `.env` (the legacy `master` Dockerfile in
  `beer-passport-server` still contains the old copy step — another
  reason `master` must never be built for production).

## 9. Sources

- Repositories as cloned 2026-12-06: `beer-passport` `release/2.0`
  @ `8086eea`, `beer-passport-server` `release/2.0` @ `c61f570` and
  `master` @ `54b44bd`, `beer-passport-admin` `master` @ `d41fd79`,
  this hub @ `a3eb046`.
- AWS inventory + SSM inspection, 2026-12-06 (CTO-supplied snapshot;
  this pass has no AWS access and did not independently verify AWS).
- Live-site checks, 2026-12-06: admin frontend bundle contents and the
  analytics endpoint behaviour (parent-verified in the signed-in
  browser).
- Drive folder `1xokyhsZuCO6VnNcf9Ekd4LiYGH4OwXdr` (10 documents,
  modified 2026-10-09 → 2026-12-03): all infrastructure plans in Drive
  predate the production host and are treated as historical. No secret
  values were found in the Drive folder; the only key material is one
  SSH **public** key in the Lightsail Setup Guide (2026-10-27), which
  is not an exposure.

## 10. Status matrix (2026-12-06)

| Component | Current evidence | Status | Confidence | Follow-up needed |
|---|---|---|---|---|
| Mobile app V2 (`release/2.0`) | P0.1–P0.11 all merged (PRs #46–#56, #59); CI, suites, exports green per repo docs; no native build has ever run | Implemented | High | EAS restoration (`issues/013`); device verification of native modules |
| Mobile app V1 (`main`, in the field) | Preserved baseline; server contract kept backward compatible (server PR #58 decisions) | Implemented | Medium | Retirement/version policy: TD-6 still proposed, not accepted |
| App server API (production) | 2026-12-06 snapshot: container up ~20h; `/health` and `/` HTTP 200 locally and via Caddy | Working at inspection | High | None immediate |
| App server source (`release/2.0`) | Postgres schema, `/health` route, hardened Dockerfile, publishers and runbook on the branch | Implemented | High | — |
| Server release pipeline | `publish-server-image.yml` (push-triggered, OIDC→ECR, attested); manual migration publisher; coordinated release workflow in admin repo | Implemented | Medium | Confirm `BP_COORDINATED_RELEASE_ENABLED` state and which path ran the last deploy (CTO, GitHub settings/Actions history) |
| Admin frontend (production) | Live bundle at admin.beer-passport.com contains current `master` features incl. Analytics page; Netlify is the publish path per repo evidence | Working at inspection | High | None immediate |
| Admin API (production) | Snapshot: container healthy, up ~3 days; real health route `/admin-api/v1/health` in code (root-path 404s in the snapshot are expected) | Working at inspection | Medium | Next inspection should check `/admin-api/v1/health` through Caddy directly |
| Admin Analytics endpoint (production) | Merged on `master` (PR #55, 2026-12-05); live API returns unmatched-route 404 “Resource not found.” in the signed-in browser | Broken | High | Redeploy admin API from current `master`; verify 200/503, never 404; then GA4 owner setup |
| Postgres (production host) | Snapshot: healthy, `pg_isready` accepting, data on dedicated 16 GiB volume | Working at inspection | High | Restore test (see backups row); capacity watch |
| Production host capacity | ~909 MiB RAM, ~243 MiB free at inspection, no swap; root disk 51% used | Working at inspection | Medium | CTO: consider tier increase or swap; alert on memory pressure |
| ECS / Fargate path | Cluster exists; service desired 0 / running 0; target group has no load balancer | Configured but inactive | High | CTO decision: retire the stale cluster/TG/security groups or document them as retired |
| EFS `mysql-efs2` | Available, encrypted, mostly Archive class; not mounted on the live host; holds recovered legacy MySQL datadir | Configured but inactive | High | Keep frozen until §7 item 2 closes; then CTO retirement decision (ongoing Archive cost) |
| EC2 recovery instance | `beerpassport-efs-recovery-temp` stopped | Configured but inactive | High | CTO decision: keep for a possible re-recovery or terminate |
| S3 beverage images | Bucket exists; admin discovery import writes approved images to it (code + runbooks) | Implemented | Medium | Spot-check recent import artefacts after the next manifest import |
| S3 DB backups bucket | Bucket `beerpassport-prod-db-backups-…` exists; contents not inspected | Unknown / needs verification | Low | Confirm what writes there and when; test a restore |
| Lightsail snapshots (release gate) | Coordinated release requires an available <24h snapshot of `beerpassport-prod` | Implemented | Medium | Confirm a snapshot cadence exists outside release days |
| CloudFront admin distribution | `E2PPA2RPT75J9Q` enabled, origin = `beerpassportadmin` S3 website; only referenced by a legacy manual npm script | Configured but inactive | Medium | CTO decision: disable/remove, or document as intentional fallback; remove the stale `deploy` script either way |
| Firebase Auth | Admin sign-in verified live 2026-12-06; mobile + server code paths current | Working at inspection | High | Billing check (next row) |
| Google Cloud billing (Firebase project) | CTO reported 2026-12-05: billing past due, project at risk; not independently verified in this pass | Unknown / needs verification | Low (report only) | CTO verifies billing for `beerpassport-b31d8` in Google Cloud Console immediately |
| Firebase Remote Config (version gate) | Client implemented (P0.3a), fails open to bundled defaults; console parameters are an outstanding owner checklist item | Implemented | Medium | CTO creates the six console parameters per mobile `docs/version-gate.md` |
| Firebase Analytics / GA4 reporting | Mobile instrumentation implemented (P0.11); admin dashboard implemented on `master` but endpoint Broken (above); GA4 property ID, service-account grant, and 4 custom dimensions are outstanding owner setup | Unknown / needs verification | Low | Complete owner setup in admin `docs/ANALYTICS.md`; DebugView check after a rebuilt mobile binary |
| Firestore / Cloud Functions | Legacy Oct-2026 paths in hub docs; mobile Firestore use is commented out; rules/deploy state not re-verified | Unknown / needs verification | Low | CTO decides retirement or confirms current state |
| Expo / EAS release path | Profiles/channels configured in `eas.json`; no EAS build, submit, or OTA has run for V2; recovery plan is documentation-only | Configured but inactive | High | Execute `issues/013` stages (CTO-owned Mac/Xcode and account steps) |
| Companion website (`beer-passport-web`) | Hosts association files/pages per mobile `docs/deep-links.md` (checked 2026-12-04); assetlinks fingerprint still a placeholder pending Play App Signing | Implemented | Medium | Land canonical association files in production; supply the real Play fingerprint |
| Discovery / catalog pipeline | Implemented on admin `master` (staging, review, image gates, manifests); 6,817 domestic candidates staged per hub records | Implemented | Medium | Batch 2 import (687 records) remains gated on CTO approval of the exact manifest |
| M1 Step 5 user-data reconciliation | Preflight says no load performed; live admin showed 294 users; Dec 6 snapshot confirms a live database but not identity continuity | Unknown / needs verification | Medium | Read-only 7-table manifest comparison, recorded in `CURRENT_STATE.md` |
| CI pipelines (all repos) | Workflow files verified in this pass; run history not audited except the reported 2026-12-05 admin release failures | Implemented | Medium | Review Actions history when closing the analytics-endpoint fix |
| Secrets management | Secrets Manager entries exist (names verified); host env files root-only; OIDC publishers; Nov 2026 baked-`.env` incident credentials recorded as rotated | Implemented | High | Keep legacy `master` server Dockerfile out of any build path (it still copies `.env`) |
