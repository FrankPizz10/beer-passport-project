# Riley local activity recovery

## Outcome

The active local database had no Riley beer logs or badges. A preserved local
volume contained 12 logs and 2 badges. The records were mapped by catalog names
and restored transactionally to the active database. The original volume and
Auth export were retained. The local API was rebuilt and replaced without
replacing the database. Its image provenance matched the backend checkout,
including the dirty input fingerprint. That checkout contains unrelated artwork
changes, which were left untouched.

## Implementation

On synthetic Frank launches, the hub verifies Riley's local Auth and profile,
then runs the existing scoped API fixture to add missing baseline activity.
Login mode remains unchanged. Existing logs and badges are preserved. The
baseline cannot reconstruct personal changes after deletion of their volume.

## Verification

The host CLI suite passed 150 tests with 2 skipped. The Frank suite passed 13
tests. `git diff --check` passed. The API health endpoint reported a healthy
database. The rebuilt image matched the current backend input fingerprint.
Frank's simulator was restarted against the verified shared services.

## Remaining work

Frank reviews the hub PR. Commit and merge decisions remain with Frank. The
backend checkout was dirty during the rebuild, so a clean release build should
be made after the artwork work is committed and reviewed. Preserve the local
database volume and Auth export to retain personal changes.
