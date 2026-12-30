# Paired iOS workflow handoff

## Objective worked on

Resolve the D3f screenshot mismatch workflow, separate Frank and Codex
simulator sessions, and improve the next chat's handoff.

## Changes actually made

Mobile launchers reserve explicit devices, isolate Metro and native caches,
and borrow shared services. The verifier checks the selected account and
resolves the synthetic category by name. Capture waits for the expected
text on consecutive primary display frames. The hub reports session
identity and protects shared services while simulator leases exist.

## Repositories, branches, and commits involved

- [Mobile PR 108](https://github.com/FrankPizz10/beer-passport/pull/108):
  `codex/mobile-simulator-workflow`, `ec7ca295`.
- [Hub PR 59](https://github.com/FrankPizz10/beer-passport-project/pull/59):
  `fix/paired-mobile-service-guards`, implementation `c5ca8bb2`.

## Tests and results

- Local `./bp check mobile`: passed, including 240 Jest tests.
- Local hub `python3 -B -m unittest discover -s scripts -p test_bp_cli.py`:
  65 passed.
- iOS 27.2: iPhone 18 Pro Max and 17e ran together on ports 8081 and 8082.
  Codex passed Home, category and Beer Detail flows. Light and dark captures
  showed Local Demo IPA. The original text size and appearance were restored.
- CI results are linked from the PRs.

## Decisions made

Use separate explicit device leases and synthetic accounts. Paired launchers
require existing local services and leave their ownership unchanged.

## Outstanding issues and risks

The original splash mismatch has no confirmed cause. The selected Xcode
lacked Simulator.app; DeviceHub and CoreSimulator worked. Android native
verification remains deferred. The 17e's original accessibility text size
made the Home smoke assertion fail; standard text size passed.

## Next recommended action

Frank reviews both PRs. After merging, fetch the mobile integration head,
check `./bp status`, `./bp services` and `./bp doctor mobile`, and follow
the mobile README's paired launch instructions.

## Follow-up: primary hub readiness

Hub [PR 61](https://github.com/FrankPizz10/beer-passport-project/pull/61),
branch `fix/franksim-readiness`, adds peer-worktree backend verification,
human-readable status, existing Auth export import, and guarded Frank text
size and shutdown waiting. It does not seed fixtures automatically. The
primary hub was temporarily checked out detached at the PR implementation
commit for live verification; its untracked files and legacy mobile lease
were preserved. Frank owns merge decisions.

Local startup (5), CLI (70), Frank simulator (12), and isolated Docker
integration tests passed. Startup diagnostics CI passed at the implementation
commit. From the primary hub, status, launch, Frank status, stop and relaunch
were exercised. Riley's profile appeared on iPhone 18 Pro Max at standard
text; Codex ran on a separate iPhone 17e and Metro. Stopping Frank preserved
Codex, Auth and the exact API/PostgreSQL containers. Cached builds were reused;
no native rebuild was needed. The Docker harness was isolated from active iOS
leases after its first attempt correctly refused shutdown in their presence.

The backend owner's recorded revision differs from its current checkout; the
record does not prove the image revision. Reconcile only after borrowers stop
and ownership is established. The primary hub's legacy mobile manager PID
was absent, but its record remains for reviewed orphan reconciliation. Auth
is managed from the feature worktree and was restored from its existing export;
both Riley and Jamie matched existing profiles. The feature-worktree Auth,
primary Frank and task-started Codex sessions were running at handoff. Live
shared shutdown guard attempts were rejected by automatic approval review;
isolated guard coverage passed. Direct shutdown outside the guarded workflow
can still interrupt borrowers.

Next: Frank reviews PR 61 and its current CI. After merge, align the primary
hub with the merged integration head once its running session is no longer in
use, and schedule reviewed reconciliation of the stale records and backend
revision before any shared-service maintenance.
