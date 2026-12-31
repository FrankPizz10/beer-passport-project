# P2 approved asset inventory and policy kit (Dec 30, 2026)

Reconciled with final Admin #88 at 9693192 (merged to staging/2.0).
First wave: 17 identities, 34 Day/Night masters, all hashes match mapping.
Registry SHA-256: 821c22f8c60717d998d4b0e74a61385b0c93ec03c2716ed43d4c042d9a7bbad6
All 17 per-document digests verified against Node JSON.stringify semantics.

| ID | Role | Intended assignment | Derivative slot, provisional size |
|---|---|---|---|
| AV-01..AV-13 | avatar | matching curated avatar ID | avatar.profile, 96 x 96 contain |
| HERO-01 | scene | home.hero | home.hero, 360 x 180 contain |
| VISA-01 | collection_stamp | global.stamp.generic | stamp.generic, 96 x 128 contain |
| VISA-02, VISA-03 | collection_stamp | library-only | stamp.library, 96 x 128 contain |

Assignment targets and derivative slot names are separate contracts at pinned
Server staging f88ba8c6d05de434cbdbc0763f390be04a3da135: resolver assignment
targets accept three segments (global.stamp.generic); policy derivative slot
names accept up to two segments. No collection assignment inferred for
VISA-02/03. Dimensions are provisional staging pilot values for Frank's review
and native visual acceptance.

Provenance: owner-confirmed (Frank and Muse, no third-party artwork, text or
marks), not independent legal verification. Source validation checked scanner
records, per-variant source IDs, folder URLs, rights, paths, byte sizes and
full SHA-256 hashes; scanner found 34 assets, no errors or duplicates.
Masters unchanged.

## Avatar safe-circle evidence

Server radius() measures outer corners of every nontransparent pixel;
1024 px masters, limit 409.6 px. Final evidence
(Admin scripts/artwork-inventory/avatar-safe-circle-evidence.json):
**14 of 26** variants outside. Prior 15 count was incorrect.
Historical report of 8 used pixel-center/bbox method; preserved as historical.
Ingestion fits derivatives to the safe circle; masters preserved; previews
local, derived from fitted output in P3.

Outside (radius px): AV-01 day 472.155, night 426.808; AV-02 night 418.628;
AV-03 day 434.35, night 427.825; AV-04 night 425.409; AV-05 day 458.764,
night 447.493; AV-07 day 476.765, night 476.945; AV-08 day 411.3;
AV-11 day 436.331, night 414.772; AV-13 night 483.588.
Within: AV-02 day 386.339; AV-04 day 401.14; AV-06 day/night 360.05;
AV-08 night 362.195; AV-09 day 381.084, night 382.744; AV-10 day 365.274,
night 363.418; AV-12 day 359.035, night 377.719; AV-13 day 400.739.

Classification: managed preparation 17 identities. Bundled-only: UI-01..04,
screen packages, app icon, splash. Awaiting review: scenes, glassware,
brewery art, per-collection stamps, passport covers (verify DEC-009).
Source-only: contact/source sheets, previews. Blocked: none first wave.

## P3 preparation (Admin repository paths)

Scanner with reviewed annotations (role, variant, slot, rights, approval;
provenance.source_id equals policy sourceId, source URL equals provenance URL):

```sh
python3 scripts/artwork-inventory/artwork_inventory.py scan /path/to/masters \
  --out /tmp/manifest.json --annotations /path/to/reviewed-annotations.json
python3 scripts/artwork-inventory/policy_prep.py \
  scripts/artwork-inventory/first-wave-mapping.json \
  --assignments scripts/artwork-inventory/first-wave-assignments.json \
  --manifest /tmp/manifest.json \
  --source-dir /path/to/masters \
  --registry-out /tmp/registry.json \
  --ledger-out /tmp/ledger.json
node scripts/artwork-inventory/check-server-policy-contract.cjs \
  /tmp/registry.json \
  /path/to/beer-passport-server \
  f88ba8c6d05de434cbdbc0763f390be04a3da135
```

Compare registry digest with value above. Re-run after any source change;
hash mismatch fails closed.

## P3 gates
Pending: this Hub PR merge, P1 local storage readiness, Frank approval of
provisional pilot dimensions. Registration, ingestion and publication require
separate authorization. No auto-approval.
