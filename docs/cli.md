# BeerPassport CLI

Run `./bp` from the project hub. It uses Python's standard library and calls existing repository tools; it does not install dependencies, change global PATH, or modify repository configuration.

## Start here

For implementation checkouts, use `./bp worktree`. See the
[worktree guide](agent-worktrees.md) for preflight, recovery and cleanup.

```bash
./bp status                 # local workspace and readiness
./bp status --branches      # checkout paths, branches and associated sessions
./bp status --owners        # lease records and controller evidence
./bp franksim status        # inspect Frank's session and ownership
./bp launch status          # recorded launch progress and next action
./bp --help
./bp up --help              # syntax, examples and effects
./bp guide                  # terminal-only help browser
```

Commands never require the guide. It displays help and never executes a selection.
Status, diagnostics and recovery plans are readable by default, including in
pipes. `--human` remains accepted for status commands. Scripts should request
`./bp status --json` or `./bp franksim status --json` explicitly. For the
previous JSON-lines streams, use `--jsonl` with either status command.
`./bp services --json`, `./bp doctor --json`, `./bp doctor mobile --json` and
`./bp runtime mobile --json` select machine output for those commands. Read-only
recovery reports also accept `./bp fix --json`, `./bp fix reset --plan --json`
and `./bp fix inspect auth --json`. They return a versioned object containing
the report text, resource states and issues. Approval and execution remain interactive.

### Reading the dashboard

The terminal dashboard shows services, simulator leases, checkout branches,
command availability and issues. Green indicates verified state, bold identifies
headings, magenta marks borrowing or reservations, yellow indicates
uncertainty or attention, and red indicates a block. Text remains meaningful
with `NO_COLOR` set. Headings use the terminal's foreground for light and dark
themes. Piped output is plain text without terminal escape sequences.

Command results describe observed resources and include a reason. An already
running simulator can be used even when a dependency's controller record is
stale. The launcher still rechecks the release and device when invoked.
Auth endpoint responses and shutdown ownership are reported separately.
The probe checks HTTP responses and application configuration, which does not
establish emulator compatibility. A reuse candidate needs launch-time checks.

### Diagnostics and force shutdown

```bash
./bp fix
./bp fix reset --plan
./bp fix reset             # interactive approval and guarded launch
./bp --owner-hub /absolute/path/to/owning/hub fix archive auth --plan
./bp fix inspect auth
./bp fix repair auth --plan
./bp fix repair auth --apply <plan-id>
./bp fix resume auth --plan
./bp fix resume auth --apply <plan-id>
./bp fix archive <component> --plan
./bp fix archive <component> --apply <plan-id>
./bp down --force shared --plan
./bp down --force shared --execute <plan-id>
```

`fix` and plan commands are read-only. Auth repair requires an interactive
approval of the displayed plan ID. It checks the controller, listener ancestry,
borrowers and simulator inventory, exports live Auth into a private Git metadata
directory, rechecks evidence and restarts the verified controller using that
export. It stops if any check is uncertain. Recovery briefly interrupts Auth
requests. Keep the backup until the restored data has been verified. A separate
working export is used for subsequent launches and updated on clean emulator
exit. The original recovery backup remains untouched. The existing bp manager owns the
replacement. Its PID, guard and both listener ancestries must match before the
working export is published. Startup failures retain the previous pointer and
a private pending record with the backup. The manager emits only fixed diagnostic
categories for Firebase output.

### Recovering after a failed restart

Keep the hub worktree and private Git metadata intact. Inspect
`./bp fix resume auth --plan` from the same hub and mobile checkout. The plan
can start the saved working export when resources are absent, finalize a
verified replacement, or cancel a pending recovery when the original controller
is still verified healthy. Review the action and use
`./bp fix resume auth --apply <plan-id>` interactively only when approved.

An unverified live process, occupied port, changed pointer, or unresolved lease
blocks resume. Ask the session owner to inspect it. Use the owning hub's normal
stop only after ownership and borrowers are verified. Archive a stale record
only when the archive plan establishes resource absence. Preserve the original
backup and pending state throughout. Do not delete records or kill unknown PIDs.

The worklist uses `--owner-hub` to select a checkout belonging to the same
Git repository. This runs the current CLI against that checkout's records
without switching branches or requiring its older CLI to support recovery.
Selection supports inspection, archive, guarded shutdown and simulator stop.
Auth restart and resume require an updated CLI in the owning checkout.
An absent or unverified checkout blocks selection. The reset plan is read-only.
It evaluates archive prerequisites in dependency order, shows the saved export,
shared service evidence and blockers, and identifies the next available action.
The reset plan defaults to a short summary. Use
`./bp fix reset --plan --verbose` for ownership and container evidence or
`./bp fix reset --plan --json` for the status, reason codes, blockers, actions,
approval requirement and launch readiness. A ready plan may start an empty
local Compose project or restart exact previously owned containers. Unleased
stopped containers and uncertain ownership remain blocked. A verified peer
Auth controller can be reused when its checkout and listeners match.

Terminal hangups request shutdown of the controller's own launcher. An abrupt
kill can still leave a live orphan. Recovery never signals a process based on
a stored PID. A refused private socket can be treated as abandoned only after
the recorded child group and other resource checks establish absence. Legacy
records without sufficient evidence remain blocked for owner investigation.
Simulator archival checks the recorded device where available.

Run `./bp fix reset` in a terminal to approve each eligible stale record archive.
It rechecks evidence after each approval and can launch Frank using the existing
healthy shared stack and saved Auth export. The launch can fetch the dedicated
mobile release, install dependencies, build the native client and boot a free
device. It never rebuilds the shared stack or stops active sessions. If the saved
export lacks Riley, the proposed launch uses normal login. A missing database
profile can still prevent Riley sign-in. No seeding is performed.

If a step fails, rerun the plan. Completed archives remain in private Git
metadata. Active or uncertain controllers are preserved. Resolve them through
their verified owner before retrying. A pending Auth recovery must be resolved
with the resume workflow first.

Archival moves the original record into a private Git metadata directory after
interactive approval and checks for absent resources. Stopped containers still
count as resources. The plan checks the checkout path and filesystem
identity, current Git revision, configuration fingerprint, actual ports, controller and child
process group, checkout working directories and simulator inventory. Shared
records also require the recorded containers and Compose project to be absent.
Legacy Auth and Frank records can be considered for archival when Git
registration, recorded revision ancestry, canonical path and inode establish
checkout continuity. A changed device ID alone is insufficient. The plan also
requires an exited controller, absent control socket, no unexplained checkout
processes and free relevant ports. Frank's recorded simulator must be shut down.
Auth waits for recorded borrowers to be reconciled first. These checks do not
identify every detached process, and archival only moves the record. Legacy
shared records without resource evidence remain protected. Missing or changed
evidence blocks approval. A changed inode remains blocked.

Checkout working directories can also be inherited by development tools.
The legacy check recognizes specific MCP server launch forms under the Codex
MCP host, including Safe Git, Docker and the AWS proxy. An arbitrary process
with the same working directory remains a blocker. The error identifies the
process ID or unavailable inventory so its owner can investigate. No process
is signalled by this check.

A normal Git advance permits archival when the other checks pass. The current
revision, device and inode participate in the plan ID, so changed evidence
invalidates approval.

The CLI checkout version in status compares HEAD with the locally stored
`origin/main` reference. Run `git fetch origin` explicitly in the hub to
refresh that reference, then inspect status again. Fetching does not update
the active branch. Review the branch before deciding how to integrate changes.

Force shutdown supports the current hub's verified shared containers only.
The plan requires an exact verified container set and no active or unresolved
Auth, mobile, Admin, Frank, simulator or shared-reservation dependencies.
Occupied dependency ports and unreadable ownership records also block it.
Execution requires
an interactive terminal and the user to type the displayed confirmation.
Codex must obtain explicit approval for the specific plan before execution.
The command revalidates the plan under the admission and lifecycle locks.
It stops the listed containers with Docker's normal stop operation and retains
volumes. Unknown ownership, changed plans and conflicting leases are rejected.
Other hubs, simulators and Auth are never stopped by this command.

`Owned here` refers to the current hub worktree. Another hub can own a resource
even when its checkout points at the same repository. `Borrowable` indicates
compatible shared resources that this hub can use without gaining shutdown
rights. The reservation column reports observed shared-service reservations.
An iOS live lease requires a matching controller, process identity, booted device
and Metro listener. It does not verify app health or sign-in. Unknown or stale records should be preserved for
inspection. `--owners` shows the hub paths and evidence behind the labels.

Git branches have no inherent owner. The Session column associates a checkout
with a verified local controller where possible. `--branches` shows full paths
and identifies detached mobile commits matching the local release reference.
Remote freshness and pull requests are unchecked. Command availability describes
the current hub checkout for both Frank and Codex. Conditional commands perform
their own checks when invoked. No status command starts or stops resources.

### Machine-readable output

```bash
./bp status --json
./bp franksim status --json
./bp launch status --json
```

Each explicit `--json` command emits one JSON object with `schema_version: 1`
on stdout. Status includes `checkout`, `leases`, `devices`, `readiness` and
`next_action`. Frank status includes `lease`, `devices` and `session_health`.
Launch status includes `counts`, `tasks`, `next_action`, `source` and
`evidence`. Errors and diagnostics may go to stderr. Check the exit status
before consuming output. The legacy JSON-lines format remains available with
`--jsonl` on workspace and Frank status.

Status checks are local and read-only. A recorded lease is a reservation and
does not establish a live owner. A verified device process identity does not
establish app health or sign-in. A borrowed stack belongs to another worktree
and retains its owner's shutdown rights. A stale backend revision means the
checkout differs from the recorded revision. The running image's source is
unverified. Unknown means the available checks could not establish the fact.
Remote branches and PRs remain unchecked. Launch progress is a summary of the
recorded ledger, including separate merged, historical and unknown categories.
It does not verify deployments or current acceptance. Follow the recorded next
action only after checking current PRs, dependencies and branch heads.

## Agent workflow

Prefer `./bp` for supported workspace status, readiness diagnostics, repository checks, mobile simulator launch and resumable native verification. Use direct repository commands only for focused checks or operations not exposed by `bp`; note the specific bypass and reason in the handoff. `bp` is a wrapper, not a substitute for checking remote branch/PR state or for repository CI requirements. Resolve the target repository's pinned runtime once before invoking its tools. For mobile, use the checked-in `.nvmrc` and `packageManager`/`engines` declarations to select Node and npm consistently; preserve the committed lockfile and use `npm ci` when dependency installation is required.

`./bp runtime mobile` reports the available installation matching the repository's numeric `.nvmrc` and exact npm `packageManager` pin, when present. `./bp exec mobile -- npm run typecheck` runs a command in that checkout with the selected bin directory prepended to a child-only PATH. Selection checks the current PATH and standard `$NVM_DIR/versions/node` (default `~/.nvm/versions/node`), without installing anything. Major-only and numeric version pins are supported; other managers are usable when their installation is already on PATH. Missing pins and unavailable matches produce a diagnostic. Server declares Node 24 and npm 10.9.4 for its application runtime; its CI and migration image use Node 26. These commands do not alter the runtime used by other `bp` commands: to run a supported wrapper with a selected runtime, invoke `./bp exec mobile -- /absolute/path/to/hub/bp check mobile`. A mixed PATH can still resolve npm from another installation when the selected Node bin lacks npm; verify both versions until that limitation is fixed.

## Repository paths

Defaults are the current hub and sibling checkouts `Frontend/beer-passport`, `Backend/beer-passport-server`, and `Admin/beer-passport-admin`. Override them with `BP_HUB_ROOT`, `BP_MOBILE_ROOT`, `BP_SERVER_ROOT`, or `BP_ADMIN_ROOT`. Before any repository-specific command runs, `bp` reads the local `origin` URL and checks it against the expected BeerPassport repository. HTTPS, SCP-style SSH (`git@github.com:owner/repo.git`), and `ssh://` GitHub remotes are supported. This is local and read-only; it makes no network request. Git worktrees are accepted because origin lookup runs in the configured worktree. Missing checkouts, non-Git directories, absent origins, and mismatched repositories return a concise error and exit nonzero. Missing executables and underlying failures also return clear errors and preserve the child exit code.

## Commands and exact checks

| Command | What it runs |
|---|---|
| `./bp runtime {mobile|server|admin}` | Report a matching local Node installation and npm pin, if declared. |
| `./bp exec {mobile|server|admin} -- <command> [args...]` | Run the exact argument vector in the validated checkout with that runtime in the child PATH; propagate exit status. |
| `./bp status [--human|--json|--jsonl]` | Local checkout, ownership records and read-only readiness evidence. See output formats above. No remote probes. |
| `./bp launch status [--json]` | Summarize recorded backlog states and the next action in the launch status page. |
| `./bp doctor` | Existing `scripts/startup.py --local` diagnostics for hub, mobile, server and admin checkouts, in order. |
| `./bp services` | Bounded TCP availability checks for local ports 54329 (PostgreSQL), 9099 (Auth Emulator), 3000 (API) and 3001 (admin). `busy` means only that a listener answered; it does not prove identity or health. |
| `./bp doctor mobile` | `npm run --silent ios:doctor -- --json` in the mobile checkout. Reuses the mobile read-only iOS doctor. |
| `./bp verify mobile [--resume]` | `npm run --silent ios:verify -- [--resume]` in mobile. Reuses A3's existing native verifier; `--resume` is passed through. |
| `./bp check mobile` | Sequentially runs `npm run lint`, `npm run format:check`, `npm run typecheck`, then `npm test`. Stops at the first failure. |
| `./bp check server` | Sequentially runs `npm run lint`, `npm test`, then `npm run build`. Stops at the first failure. It does not run the CI-only disposable PostgreSQL integration/release checks. |
| `./bp check admin` | Sequentially runs `npm run lint`, `npm run format:check`, `npm test -- --watchAll=false`, then `npm run build`. Stops at the first failure. |
| `./bp context A4` | Prints the local path to the approved A4 API contracts brief, `issues/015-api-contracts.md`. |
| `./bp up shared` | Uses the established `beerpassport-local` Compose project, preserving its named-volume identity. It checks container IDs, project/service labels, Compose working directory, expected loopback port mapping, persistent PostgreSQL volume and health. The API must use `docker-compose.local.yml`. A legacy PostgreSQL container using `docker-compose.yml` can be borrowed when its Docker Compose configuration hash matches the resolved local PostgreSQL definition, and the project, working directory, loopback mapping, volume and health checks pass. The API health endpoint must also respond. A different or unavailable hash requires owner coordination. This legacy exception never grants shutdown ownership. Foreign, incompatible or unverifiable services are preserved, with the failed verification condition reported. |
| `./bp up mobile` | Calls the existing `npm run --silent ios:simulator` launcher in normal authentication mode. An active session is reused only when its recorded checkout, revision and authentication mode match the request. That launcher may start its documented local emulator/API dependencies and may build/boot the iOS simulator. |
| `./bp up mobile --synthetic-auth` | Calls the existing `ios:simulator:test` synthetic cohort mode explicitly. Normal mode never silently switches to test accounts. |
| `./bp up admin` | Requires existing PostgreSQL and Auth Emulator listeners, then calls `bash scripts/dev-local.sh`. The existing launcher verifies Firebase project configuration and local service ports before starting. |
| `./bp down --owned [shared|mobile|admin|all]` | Rechecks checkout identity and live ownership. Shared services stop only the exact recorded container IDs after rechecking Compose project/service labels; the lease remains with those stopped IDs so a later `bp up shared` can restart those exact containers with Compose recreation disabled. Mobile/admin request shutdown through a private run-specific Unix socket using the current lease session; the manager rechecks ownership and signals only its own unreaped `Popen` session. Shutdown permits revision changes when the canonical checkout path and filesystem identity match. Volumes are retained. Missing, stale, changed or borrowed ownership is preserved. |

The local `check` commands are intentionally explicit and do not claim to reproduce every CI job. For example, mobile CI also runs Expo dependency/doctor/export and separate test suites; server CI includes database integration and deployment checks; admin CI has additional project specific gates. Consult each owning repository's current workflow for its complete required validation.

The opt-in Docker lifecycle integration harness runs with `BP_RUN_DOCKER_INTEGRATION=1 python3 -B scripts/test_bp_shared_integration.py`. It uses the real `bp` shared up/down implementation with a temporary server checkout, unique Compose projects, dynamically allocated loopback ports, a disposable PostgreSQL volume, and isolated lease/lock directories. It verifies project/port/volume/network isolation before Docker mutations and removes only containers, the volume and networks whose labels match its unique fixture. The default CLI test suite skips this Docker test unless explicitly enabled.

Service leases and atomic per-component startup/service locks are stored under the hub's ignored `.git` directory with restrictive permissions. The kernel releases locks after interrupted processes, so stale lockfiles do not block recovery. Leases alone never grant shutdown rights: Compose project labels and exact container IDs or a manager’s guard and authenticated socket session are checked again. Missing, inaccessible, mismatched, stale, or unresponsive sockets fail closed and preserve ownership. A compatible Compose service without a matching lease is borrowed and never receives shutdown ownership. A stale/reused PID with no live guard is never signalled. `doctor` and `services` are diagnostic only and do not restart anything. `up` returns an explicit conflict when ownership cannot be established.

Exit status is the first child command's status. CLI usage errors return 2, missing checkout returns 2, an unavailable executable returns 127, and an executable launch error returns 126.

### Frank's iOS simulator

From the primary `ProjectHub/beer-passport-project` checkout, keep the launcher terminal open while using the simulator. The default is iPhone 18 Pro Max, standard (`large`) text size, and Riley automatic authentication. The manager sets text size only after verifying the live launcher's device lease. For feature acceptance and deferred checks, follow the [mobile verification policy](ENGINEERING_WORKFLOW.md#mobile-verification-policy). Use the separate Codex feature-checkout workflow below for agent verification.

```bash
./bp franksim             # iPhone 18 Pro Max, synthetic Riley sign-in
./bp franksim 18          # iPhone 18
./bp franksim 18p         # iPhone 18 Pro
./bp franksim 18pm        # iPhone 18 Pro Max
./bp franksim 17e         # iPhone 17e
./bp franksim 18p login   # normal login and registration
./bp franksim status
./bp franksim stop        # from another terminal
```

The launcher fetches `origin/release/2.0` and advances only the clean,
detached `Frontend/beer-passport-frank-release` worktree by fast-forward.
It preserves other branches and refuses dirty or divergent worktrees. The
first run installs the committed mobile dependencies and may build a native
client. Compatible builds are cached per owner and device.

The launcher chooses an available unowned device. A booted device without
a verified lease is also preserved. If every matching device is occupied,
an interactive terminal asks before creating one. Noninteractive launches
fail safely. Missing models or runtimes need an Xcode runtime installed by
the owner. DeviceHub and Simulator GUI absence is reported, and CoreSimulator
continues headlessly when possible. Stopping Frank shuts down a simulator
only when the launcher booted it and still verifies its lease.
Stop waits for that simulator's asynchronous shutdown before returning; if its
state cannot be verified, the command reports the uncertainty and preserves it.
On first launch iOS may ask to open the development app, followed by Expo's
developer-menu introduction. Confirm Open and close the developer menu.

Riley is the existing local synthetic fixture reserved for Frank. On each
synthetic launch, `bp` verifies the local Auth identity and database profile,
then runs the API's scoped Riley activity fixture against the verified local
API. It adds missing beer activity and one completed collection badge in a
transaction. Existing activity is preserved. This restores a baseline if the
database was replaced, provided the Riley identity and catalog fixtures still
exist. It cannot recover personal changes lost with a deleted volume. Preserve
database volumes and Auth exports for that purpose. A failed identity or catalog
check stops the launch with the existing data untouched. Login mode does not
run this fixture. Codex uses
Jamie. Login mode disables synthetic sign-in and clears the previous local
app session once on startup after the mobile PR is merged. Normal provider
and registration flows remain available. An older release without the
login-reset feature may retain a prior session, so sign out in the app before
using it for login testing.

The API and Auth Emulator have independent shared ownership. Frank borrows
compatible services and never stops them with `franksim stop`. The Auth
launcher imports the configured mobile checkout's existing Firebase emulator
export when present; it does not overwrite that export on exit. Frank's
launcher does not automatically run the local user seeder, which also changes
activity and admin-access records. If the default
Compose project contains stopped unleased containers, the launcher preserves
them and uses a separately verified local project and volume. If Riley is
missing or cannot be verified, inspect the export and profile and obtain any
required approval before provisioning. Stop shared services explicitly with
`./bp down --owned auth` and `./bp down --owned shared` only after all
borrowers have stopped, from the hub worktree that owns each service. Volumes
are retained. The emulator imports the existing export at startup but does not
write account changes back to it on shutdown.

Hub worktrees retain separate ownership records. When the backend ports are
already occupied, `bp` can borrow a stack recorded by another worktree of the
same hub Git repository after checking the backend checkout path and filesystem
identity, exact recorded container IDs, Compose labels, ports and volume,
PostgreSQL health, and the API health endpoint. It does not take shutdown
ownership. The simulator launcher reserves shared services under the same
admission lock used by shutdown, before checking the services. The reservation
lasts until the launcher exits, including startup failures. Shared shutdown
also checks active device leases across hub worktrees. A crashed launcher can
leave a reservation behind. Preserve it until the process and its sessions
have been independently checked, then reconcile it through reviewed local
maintenance. All hub owners must run the updated `bp` for the reservation check
to take effect. Direct Docker or process shutdown bypasses these guards.

A backend checkout revision change does not rebuild an already running image.
Status and launch report the revision recorded in the owner's lease and warn
when it differs from the checkout. The record describes when ownership was
recorded; it does not independently prove the image's source revision. After
all borrowers stop, the backend owner should inspect that image and the changed
checkout, then plan a supported restart or rebuild. Existing revision-mismatched
owner leases remain protected and may require reviewed reconciliation; do not
delete a lease or stop a container to make launch succeed.

### Codex and post-merge handoff

Codex can retain the advanced environment workflow for automation and
diagnostics. Use a separate unoccupied UDID and keep the feature checkout
selected. The paired launcher borrows shared services.

```bash
export IOS_SIMULATOR_OWNER=codex
export IOS_SIMULATOR_UDID=<unoccupied-device-udid>
export IOS_SIMULATOR_TEST_ACCOUNT=jamie
./bp exec mobile -- npm run ios:simulator:test
# In another terminal with the same environment
./bp verify mobile --resume
```

At the start of the next chat, check the PR's merged status and merge commit,
fetch the integration branch, and compare its head with the intended
checkout. Inspect `./bp status`, `./bp franksim status`, and
`./bp services` for active owners, revisions, authentication modes and
devices. Reuse a session only when its checkout, revision, owner, device,
Metro configuration and account agree. Native signature checks determine
whether the cached build can be reused. Preserve an incompatible session and
ask its owner to stop it through its original command, or use a separate
checkout and device. Never reset, stash, reseed or stop a borrowed service
as a recovery shortcut.

### Manual orphan reconciliation

An interrupted manager can leave a durable lease while a launcher or containers remain alive. Treat the lease as an ownership reservation: do not delete it to make `up` succeed, and do not signal any PID or process group recovered from it. Inspect `./bp status`, `./bp services`, and live process/container identities using read-only operating system and Docker inspection. For shared Compose, verify project labels, full container IDs, configured ports and volume identity. For mobile/admin, identify the launcher through live process ancestry and check local service dependencies. Use only a live verified control channel or an operator-held process handle to stop work; stop admin before an Auth Emulator owner. If identity is uncertain, leave resources and lease intact until identity can be established or the machine restarts. After independently confirming the exact owned resources are absent, archive/remove only that component's stale lease as a reviewed maintenance action, then retry `bp up`. Process-group containment is best effort: descendants may create another session/group or outlive the launcher, so group signaling does not prove every descendant stopped.

### Backend image provenance

The local Compose build accepts VCS_REF, BP_BUILD_DIRTY and
BP_BUILD_FINGERPRINT. `./bp up shared` supplies these values when starting a
new stack. Existing images and containers are preserved. The dashboard reads
the running container's image ID and the image creation time and labels. It
reports matching, different, untracked or unexpected evidence against the
configured server checkout. Labels are build assertions and do not establish
cryptographic attestation. A matching dirty build includes the input fingerprint.

The server PR providing `scripts/local-build-provenance.cjs` and the Compose
labels must be merged before the hub can start a new local stack with provenance.
A different or untracked image requires a separately coordinated rebuild when
no sessions depend on it. Status and diagnostics never rebuild images.

### Isolated Firebase persistence check

The opt-in test uses a unique demo project, temporary HOME and loopback ports.
It exercises Firebase export-on-exit and two reimports without using the
shared Auth service. Run it with an installed Firebase CLI and the mobile
runtime.

```bash
BP_RUN_FIREBASE_INTEGRATION=1 BP_FIREBASE_BIN=/absolute/path/to/firebase \
  ./bp exec mobile -- python3 -B /absolute/path/to/scripts/test_bp_firebase_integration.py
```

The configured server checkout needs the provenance helper and Docker labels
from server PR #96. The release branch and existing development checkout may
still lack them until their owners update those checkouts. A new shared start
fails with guidance in that case. Existing stacks are left alone.

### Shared reservation archival

After the matching Frank session record has been archived, inspect a stale
reservation with `./bp fix reservation <shared-borrow-name.json> --plan`.
Use `./bp fix reservation <name> --apply <plan-id>` for interactive archival.
The plan requires an absent controller and child group, a shut-down recorded
device, free listeners and a unique matching archived session. The original
reservation is retained under an archived name. Live or ambiguous sessions
remain protected. Reset offers eligible reservation archives after session
archival. Legacy records without sufficient evidence require owner review.

A running peer stack can be borrowed after a filesystem remount when the backend
path, inode, Git registration and revision ancestry establish continuity. Exact
container identity, Compose configuration and health checks still apply. The
original hub retains shutdown rights. For older API images missing the Riley
activity helper, Frank test mode streams the reviewed, checksum-pinned backend
helper into the verified local container. A different helper requires review
or an updated image. Existing fixture failures still stop launch.

### Restart a stopped peer stack

Preview with `./bp fix restart-shared --plan`. Apply the returned ID with
`./bp fix restart-shared --apply <id>` in a terminal. This starts the exact
recorded containers after verifying checkout continuity, ports and ownership.
It retains the original lease and volumes. Stop dependent sessions first.

### Recover an orphaned Frank launcher

Preview with `./bp fix orphan-frank <owning-hub-path> --plan`. The plan
requires an exited controller, matching launcher identity and device ownership,
an abandoned socket and a matching checkout. Apply with
`./bp fix orphan-frank <owning-hub-path> --apply <id>` in a terminal.
Approval sends SIGTERM to the verified process group. Recheck simulator
shutdown and use the normal archive and reservation workflow afterward.
Unverifiable legacy sessions remain blocked.
