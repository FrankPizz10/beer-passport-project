# BeerPassport CLI

Run `./bp` from the project hub. It uses Python's standard library and calls existing repository tools; it does not install dependencies, change global PATH, or modify repository configuration.

## Repository paths

Defaults are the current hub and sibling checkouts `Frontend/beer-passport`, `Backend/beer-passport-server`, and `Admin/beer-passport-admin`. Override them with `BP_HUB_ROOT`, `BP_MOBILE_ROOT`, `BP_SERVER_ROOT`, or `BP_ADMIN_ROOT`. Before any repository-specific command runs, `bp` reads the local `origin` URL and checks it against the expected BeerPassport repository. HTTPS, SCP-style SSH (`git@github.com:owner/repo.git`), and `ssh://` GitHub remotes are supported. This is local and read-only; it makes no network request. Git worktrees are accepted because origin lookup runs in the configured worktree. Missing checkouts, non-Git directories, absent origins, and mismatched repositories return a concise error and exit nonzero. Missing executables and underlying failures also return clear errors and preserve the child exit code.

## Commands and exact checks

| Command | What it runs |
|---|---|
| `./bp status` | `python3 scripts/startup.py hub --root <hub> --local`: local root, origin, HEAD, branch, dirty state and local branches. No network probes. |
| `./bp status` | Also reports owned or unowned state and local lease IDs for shared, mobile and admin services without printing configuration or process environments. |
| `./bp doctor` | Existing `scripts/startup.py --local` diagnostics for hub, mobile, server and admin checkouts, in order. |
| `./bp services` | Bounded TCP availability checks for local ports 54329 (PostgreSQL), 9099 (Auth Emulator), 3000 (API) and 3001 (admin). `busy` means only that a listener answered; it does not prove identity or health. |
| `./bp doctor mobile` | `npm run --silent ios:doctor -- --json` in the mobile checkout. Reuses the mobile read-only iOS doctor. |
| `./bp verify mobile [--resume]` | `npm run --silent ios:verify -- [--resume]` in mobile. Reuses A3's existing native verifier; `--resume` is passed through. |
| `./bp check mobile` | Sequentially runs `npm run lint`, `npm run format:check`, `npm run typecheck`, then `npm test`. Stops at the first failure. |
| `./bp check server` | Sequentially runs `npm run lint`, `npm test`, then `npm run build`. Stops at the first failure. It does not run the CI-only disposable PostgreSQL integration/release checks. |
| `./bp check admin` | Sequentially runs `npm run lint`, `npm run format:check`, `npm test -- --watchAll=false`, then `npm run build`. Stops at the first failure. |
| `./bp context A4` | Prints the local path to the approved A4 API contracts brief, `issues/015-api-contracts.md`. |
| `./bp up shared` | Uses the established `beerpassport-local` Compose project, preserving its named-volume identity. It checks container IDs, project/service labels, Compose working directory, expected loopback port mapping, persistent PostgreSQL volume and health. The API must use `docker-compose.local.yml`. A legacy PostgreSQL container using `docker-compose.yml` is accepted as borrowed only when that file exists in the configured server checkout and is byte-for-byte identical to the tracked `docker-compose.local.yml`; arbitrary legacy definitions are rejected. This legacy exception never grants shutdown ownership. Foreign, incompatible or unverifiable services are preserved, with the failed verification condition reported. |
| `./bp up mobile` | Calls the existing `npm run --silent ios:simulator` launcher in normal authentication mode. An active session is reused only when its recorded checkout, revision and authentication mode match the request. That launcher may start its documented local emulator/API dependencies and may build/boot the iOS simulator. |
| `./bp up mobile --synthetic-auth` | Calls the existing `ios:simulator:test` synthetic cohort mode explicitly. Normal mode never silently switches to test accounts. |
| `./bp up admin` | Requires existing PostgreSQL and Auth Emulator listeners, then calls `bash scripts/dev-local.sh`. The existing launcher verifies Firebase project configuration and local service ports before starting. |
| `./bp down --owned [shared|mobile|admin|all]` | Rechecks checkout identity and live ownership. Shared services stop only the exact recorded container IDs after rechecking Compose project/service labels; the lease remains with those stopped IDs so a later `bp up shared` can restart those exact containers with Compose recreation disabled. Mobile/admin request shutdown through a private run-specific Unix socket using the current lease session; the manager rechecks ownership and signals only its own unreaped `Popen` session. Shutdown permits revision changes when the canonical checkout path and filesystem identity match. Volumes are retained. Missing, stale, changed or borrowed ownership is preserved. |

The local `check` commands are intentionally explicit and do not claim to reproduce every CI job. For example, mobile CI also runs Expo dependency/doctor/export and separate test suites; server CI includes database integration and deployment checks; admin CI has additional project specific gates. Consult each owning repository's current workflow for its complete required validation.

The opt-in Docker lifecycle integration harness runs with `BP_RUN_DOCKER_INTEGRATION=1 python3 -B scripts/test_bp_shared_integration.py`. It uses the real `bp` shared up/down implementation with a temporary server checkout, unique Compose projects, dynamically allocated loopback ports, a disposable PostgreSQL volume, and isolated lease/lock directories. It verifies project/port/volume/network isolation before Docker mutations and removes only containers, the volume and networks whose labels match its unique fixture. The default CLI test suite skips this Docker test unless explicitly enabled.

Service leases and atomic per-component startup/service locks are stored under the hub's ignored `.git` directory with restrictive permissions. The kernel releases locks after interrupted processes, so stale lockfiles do not block recovery. Leases alone never grant shutdown rights: Compose project labels and exact container IDs or a manager’s guard and authenticated socket session are checked again. Missing, inaccessible, mismatched, stale, or unresponsive sockets fail closed and preserve ownership. A compatible Compose service without a matching lease is borrowed and never receives shutdown ownership. A stale/reused PID with no live guard is never signalled. `doctor` and `services` are diagnostic only and do not restart anything. `up` returns an explicit conflict when ownership cannot be established.

Exit status is the first child command's status. CLI usage errors return 2, missing checkout returns 2, an unavailable executable returns 127, and an executable launch error returns 126.
