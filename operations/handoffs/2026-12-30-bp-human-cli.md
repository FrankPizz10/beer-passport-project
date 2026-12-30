# Hub CLI handoff

## Objective worked on

Improve read-only status, launch progress and CLI help while preserving lifecycle safeguards.

## Changes actually made

Added terminal summaries, explicit versioned JSON output, legacy redirected output compatibility, command help and a help-only terminal guide. Added focused tests and CLI documentation.

## Repositories, branches, and commits involved

Hub branch `codex/bp-human-cli`. The review PR contains the commit and final verification evidence.

## Tests and results

Local Python unittest discovery passed with the opt-in Docker integration test skipped. Lifecycle tests required scoped execution access for local sockets and subprocesses. Docker integration remains available in CI.

## Decisions made

Use terminal detection for the default format and retain JSON lines for redirected legacy commands. Explicit JSON uses a versioned object. Launch counts describe ledger records only.

## Outstanding issues and risks

Live service and simulator health remain subject to existing launch checks. No services were started or stopped for this change.

## Next recommended action

Frank reviews the hub PR and merges it if approved.
