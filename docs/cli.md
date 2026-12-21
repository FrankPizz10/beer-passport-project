# BeerPassport CLI

Run `./bp` from the project hub. It uses Python's standard library and calls existing repository tools; it does not start or stop services, install dependencies, change global PATH, or modify repository configuration.

## Repository paths

Defaults are the current hub and sibling checkouts `Frontend/beer-passport`, `Backend/beer-passport-server`, and `Admin/beer-passport-admin`. Override them with `BP_HUB_ROOT`, `BP_MOBILE_ROOT`, `BP_SERVER_ROOT`, or `BP_ADMIN_ROOT`. A missing checkout reports its expected path and variable. Missing executables and underlying failures return clear errors and preserve the child exit code.

## Commands and exact checks

| Command | What it runs |
|---|---|
| `./bp status` | `python3 scripts/startup.py hub --root <hub> --local`: local root, origin, HEAD, branch, dirty state and local branches. No network probes. |
| `./bp doctor` | The same `scripts/startup.py <repo> --root <path> --local` diagnostic for hub, mobile, server and admin, in that order. It reports local checkout evidence only. |
| `./bp doctor mobile` | `npm run --silent ios:doctor -- --json` in the mobile checkout. Reuses the mobile read-only iOS doctor. |
| `./bp verify mobile [--resume]` | `npm run --silent ios:verify -- [--resume]` in mobile. Reuses A3's existing native verifier; `--resume` is passed through. |
| `./bp check mobile` | Sequentially runs `npm run lint`, `npm run format:check`, `npm run typecheck`, then `npm test`. Stops at the first failure. |
| `./bp check server` | Sequentially runs `npm run lint`, `npm test`, then `npm run build`. Stops at the first failure. It does not run the CI-only disposable PostgreSQL integration/release checks. |
| `./bp check admin` | Sequentially runs `npm run lint`, `npm run format:check`, `npm test -- --watchAll=false`, then `npm run build`. Stops at the first failure. |
| `./bp context A4` | Prints the local path to the approved A4 API contracts brief, `issues/015-api-contracts.md`. |

The local `check` commands are intentionally explicit and do not claim to reproduce every CI job. For example, mobile CI also runs Expo dependency/doctor/export and separate test suites; server CI includes database integration and deployment checks; admin CI has additional project specific gates. Consult each owning repository's current workflow for its complete required validation.

Exit status is the first child command's status. CLI usage errors return 2, missing checkout returns 2, an unavailable executable returns 127, and an executable launch error returns 126.
