# BeerPassport CLI

Run `./bp` from the project hub. It uses Python's standard library and calls existing repository tools; it does not install dependencies, change global PATH, or modify repository configuration.

## Repository paths

Defaults are the current hub and sibling checkouts `Frontend/beer-passport`, `Backend/beer-passport-server`, and `Admin/beer-passport-admin`. Override them with `BP_HUB_ROOT`, `BP_MOBILE_ROOT`, `BP_SERVER_ROOT`, or `BP_ADMIN_ROOT`. Before any repository-specific command runs, `bp` reads the local `origin` URL and checks it against the expected BeerPassport repository. HTTPS, SCP-style SSH (`git@github.com:owner/repo.git`), and `ssh://` GitHub remotes are supported. This is local and read-only; it makes no network request. Git worktrees are accepted because origin lookup runs in the configured worktree. Missing checkouts, non-Git directories, absent origins, and mismatched repositories return a concise error and exit nonzero. Missing executables and underlying failures also return clear errors and preserve the child exit code.

## Commands and exact checks

| Command | What it runs |
|---|---|
| `./bp status` | `python3 scripts/startup.py hub --root <hub> --local`: local root, origin, HEAD, branch, dirty state and local branches. No network probes. |
| `./bp status` | Also reports owned or unowned state and local lease IDs for shared, mobile and admin services without printing configuration or process environments. |
| `./bp doctor` | Bounded TCP availability checks for local ports 54329 (PostgreSQL), 9099 (Auth Emulator), 3000 (API) and 3001 (admin). `busy` means only that a listener answered; it does not prove identity or health. |
| `./bp doctor mobile` | `npm run --silent ios:doctor -- --json` in the mobile checkout. Reuses the mobile read-only iOS doctor. |
| `./bp verify mobile [--resume]` | `npm run --silent ios:verify -- [--resume]` in mobile. Reuses A3's existing native verifier; `--resume` is passed through. |
| `./bp check mobile` | Sequentially runs `npm run lint`, `npm run format:check`, `npm run typecheck`, then `npm test`. Stops at the first failure. |
| `./bp check server` | Sequentially runs `npm run lint`, `npm test`, then `npm run build`. Stops at the first failure. It does not run the CI-only disposable PostgreSQL integration/release checks. |
| `./bp check admin` | Sequentially runs `npm run lint`, `npm run format:check`, `npm test -- --watchAll=false`, then `npm run build`. Stops at the first failure. |
| `./bp context A4` | Prints the local path to the approved A4 API contracts brief, `issues/015-api-contracts.md`. |
| `./bp up shared` | Starts the local server Compose project after confirming port 54329 is free and a local Compose file exists. It can apply local Prisma migrations and add missing local catalog snapshot rows via `seed-local.js`; it does not reset or remove volumes. A busy unowned listener is treated as borrowed and preserved. |
| `./bp up mobile` | Calls the existing `npm run --silent ios:simulator` launcher in normal authentication mode. That launcher may start its documented local emulator/API dependencies and may build/boot the iOS simulator. |
| `./bp up mobile --synthetic-auth` | Calls the existing `ios:simulator:test` synthetic cohort mode explicitly. Normal mode never silently switches to test accounts. |
| `./bp up admin` | Requires existing PostgreSQL and Auth Emulator listeners, then calls `bash scripts/dev-local.sh`. The existing launcher verifies Firebase project configuration and local service ports before starting. |
| `./bp down --owned [shared|mobile|admin|all]` | Rechecks checkout identity and recorded process start time before stopping only the recorded owner. Shared Compose uses `stop`, never `down -v`; volumes are retained. Missing, stale or changed ownership is preserved and reported. |

The local `check` commands are intentionally explicit and do not claim to reproduce every CI job. For example, mobile CI also runs Expo dependency/doctor/export and separate test suites; server CI includes database integration and deployment checks; admin CI has additional project specific gates. Consult each owning repository's current workflow for its complete required validation.

Service leases are stored under the hub's ignored `.git/bp-runs` directory with restrictive file permissions. Leases are local hints, not proof that a service is healthy. A pre-existing listener with no matching lease is treated as borrowed and never stopped. Do not delete lease files to force shutdown; resolve ownership against the live process or Compose project first. `doctor` is diagnostic only and does not restart anything. `up` returns an explicit conflict when ownership cannot be established. Avoid using service commands while another checkout is being launched or stopped.

Exit status is the first child command's status. CLI usage errors return 2, missing checkout returns 2, an unavailable executable returns 127, and an executable launch error returns 126.
