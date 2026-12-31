# BP readable defaults

## Objective worked on

Make status and recovery output readable without flags, and improve terminal contrast.

## Changes actually made

Status and simulator status now default to dashboards in terminals and pipes.
Recovery reports use spaced headings and terminal foreground styling. Narrow
dashboards use stacked rows. Services, doctor and runtime reports default to
text. Explicit JSON flags select machine output, with `--jsonl` retaining the
legacy status streams. Read-only fix plans also accept `--json`.

## Repositories, branches, and commits involved

Project hub, `fix/cli-readable-defaults`. See the associated pull request.

## Tests and results

The Python CLI suite passed 155 tests with 2 skipped. The Frank simulator
suite passed 13 tests. `git diff --check` passed.
Read-only local checks covered status, fix, reset plan, Auth/shared inspection,
Frank status, services and mobile doctor. Mobile doctor returned incompatible
for the configured feature checkout and its occupied Metro port.

## Decisions made

Use the terminal's foreground for headings and neutral text. Honor `NO_COLOR`
and omit ANSI escapes in pipes. Preserve existing explicit status JSON schemas.

## Outstanding issues and risks

The running API has the same Git SHA as the configured backend checkout but a
different dirty-input fingerprint. The checkout changed after the build.
Active services and sessions were left running. Coordinate any rebuild with
their owners.

## Next recommended action

Frank reviews the CLI pull request. After merge, update the intended hub checkout
through the normal Git workflow to use the new defaults there.
