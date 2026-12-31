# Session handoff

## Objective worked on

Implement the BP recovery usability handoff in the hub. Frank retains merge and production decisions.

## Changes actually made

The current CLI can select an owning hub with `--owner-hub` for inspection and guarded recovery. The selector verifies that the checkout belongs to the same Git repository. It does not switch branches or require the peer's older CLI to implement recovery.

The worklist and status identify recorded ownership separately from live checks. Auth plans describe the saved export, listener, controller and possible borrowers. A read-only `fix reset --plan` lists resources, dependencies and preservation steps. Auth restart and resume still require an updated CLI in the owning checkout.

Archival permits a normal Git revision advance only when the checkout path, device and inode match and the configuration and resource checks pass. The current revision participates in plan revalidation. Legacy records without resource evidence remain blocked.

Status shows the CLI revision and compares it with the local origin/main ref. Docker diagnostics distinguish access, daemon, Compose and configuration failures without printing raw error output.

## Repositories, branches, and commits involved

Hub branch `fix/bp-recovery-usability` from origin/main. The existing C0 branch and the original handoff remain intact. Backend artwork files and the active shared stack were untouched. See the implementation PR for the commit and CI result.

## Tests and results

All startup, CLI, dashboard, guidance, recovery and Frank simulator unit suites passed on the host with local socket access. The new isolated fixture exercises selection of a peer worktree, revision changes, replaced checkout identity, Docker errors, absent Auth listeners and changed archive evidence.

The opt-in shared Docker integration passed using its temporary checkout, unique projects, ports and volumes. It verified the lifecycle and cleaned up its labeled test resources. No live Auth restart or native simulator lifecycle was performed. The default sandbox denied local socket operations, so the suite was rerun with host execution access.

## Decisions made

Keep filesystem identity checks strict. On this host the simulator record's path, inode and revision matched, while its device ID changed from 16777234 to 16777229. The normal hub revision was not the field causing this particular failure. Both the simulator and Auth records also lack the resource evidence needed for automatic archival. A remount can change a device ID, but that alone does not prove checkout continuity.

Docker was reachable from host execution. The normal hub's Compose inspection was still incomplete because the legacy PostgreSQL Compose file differed from the tracked local definition. The sandboxed run also failed Docker access. Neither result establishes shared ownership.

## Outstanding issues and risks

The existing records cannot be safely archived automatically. The saved Auth export is present. No Auth listener was verified. The simulator record is a possible borrower, and the shared record belongs to another hub. No reset or shutdown was performed. An unknown process or legacy record needs independent owner review before any maintenance action. The CLI deliberately does not offer a bulk reset.

## Next recommended action

From the updated hub, run the read-only checks below. The peer selector uses the updated CLI against the named worktree's metadata.

```bash
./bp status --human
./bp fix
./bp fix reset --plan
./bp fix archive franksim --plan
./bp --owner-hub /Users/fpizz/SoftwareProjects/BeerPassport/.franksim-readiness fix archive auth --plan
./bp --owner-hub /Users/fpizz/SoftwareProjects/BeerPassport/.mobile-workflow-hub down --force shared --plan
```

Observed output includes

```text
bp: recovery: Checkout identity changed or cannot be verified: device
bp: force shutdown: Shared checkout identity changed or cannot be verified
```

For each blocked record, have its owner independently verify the checkout, controller ancestry, listeners, simulator inventory and exact container identities. Preserve the Auth export and database volumes. Check Docker with `docker context show`, `docker info` and `docker compose version` in the host environment. Compare the two Compose files in the server checkout without publishing their contents. Keep records and processes intact while evidence is uncertain. Legacy records require a separately reviewed maintenance procedure. Use an interactive apply or execute command only after its plan succeeds and Frank approves the specific action.
