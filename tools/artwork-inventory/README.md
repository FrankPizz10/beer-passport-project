# Artwork inventory (Batch 1)

Local-only inventory scanner and manifest contract for the digital artwork
vault. Implements Batch 1 of
`product/redesign/Digital_Artwork_Implementation_Batches.md` in this hub.

It scans a local directory of exported artwork and writes a deterministic
manifest plus a findings report. It makes no network calls, does not access
Drive, does not connect to production, and writes only to the exact local
output paths you supply. Do not commit a real vault inventory or artwork;
generated outputs stay local (see `.gitignore`).

## Prerequisites

Python 3.12, standard library only. There are no dependencies to install:
image metadata is read by parsing file headers (PNG, JPEG, GIF, WebP, BMP),
which avoids adding an imaging library to the hub for this batch. The
tradeoff is that pixels are never decoded, so the manifest records whether
an alpha channel or transparency information exists, and reports
`transparent_pixels` as `null` (not measured) rather than guessing.

## Run it

From the hub repository root:

```bash
python3 tools/artwork-inventory/src/artwork_inventory.py scan \
  /path/to/exported-artwork \
  --out /path/to/manifest.json \
  --report /path/to/report.json
```

With reviewer annotations merged in:

```bash
python3 tools/artwork-inventory/src/artwork_inventory.py scan \
  /path/to/exported-artwork \
  --out /path/to/manifest.json \
  --report /path/to/report.json \
  --annotations /path/to/annotations.json
```

Run the tests (synthetic fixtures only, generated inside the test file):

```bash
python3 -m unittest discover -s tools/artwork-inventory/tests
```

## Exit behavior

- `0`: the scan completed. Individual corrupt, unsupported, or unreadable
  files do not fail the scan; they appear in the manifest `errors` array
  and the report, with a reason. A scan with errors is a partial result:
  treat the manifest as complete for the files it lists as assets, and
  review every error entry before trusting coverage.
- `2`: invalid input. The scan root does not exist or is not a directory,
  the annotations file is unreadable, not JSON, the wrong schema version,
  or contains unknown fields, or an output path cannot be written. Nothing
  is written in this case.

## What the manifest contains

Schema: `schema/manifest.schema.json`. Synthetic example:
`examples/manifest.example.json`.

Per asset, measured by the scanner: `asset_id`, `relative_path` (POSIX,
relative to the scan root), `file_name`, `byte_size`, `format` (detected by
magic bytes, never by extension; a mismatch is noted in
`extension_mismatch`), `width`, `height`, `alpha_channel`,
`transparent_pixels` (always `null` in this batch), and `sha256`.

Per asset, reviewer-owned and defaulting to neutral unknowns:
`candidate_role`, `variant_theme`, `kind` (`sheet`, `individual`, or
`unknown`), `proposed_slot`, `group_id`, `provenance` (`source_id`,
`source_url`), `rights_status`, `status`, and `notes`. The scanner never
infers ownership, approval, role, theme, or object mappings from a
filename. A file named like a Night scene still starts unassigned.

Output is deterministic: paths are sorted, JSON keys are sorted, and there
are no timestamps, so the same input directory produces a byte-identical
manifest. Symlinked directories are not descended, and a file that resolves
outside the scan root is reported as an error and not read.

## Annotations: the mapping file

Schema: `schema/annotations.schema.json`. Synthetic example:
`examples/annotations.example.json`.

Reviewers maintain a separate JSON file keyed by `asset_id`
(`sha256:<16 hex>`) or full SHA-256 from a manifest. Only the reviewer
fields above may be set; unknown fields are rejected with exit code 2 so
typos cannot silently drop review work.

Rename and change behavior, by design:

- **Rename a file:** the content hash is unchanged, the `asset_id` is
  unchanged, and its annotations still apply on the next scan.
- **Change the bytes:** the hash changes, the old annotation matches
  nothing, and the report lists it under `orphaned_annotations`. It is
  never applied to different content.
- **Duplicate content:** identical bytes at two paths produce two manifest
  entries sharing one `asset_id`. They are reported under
  `duplicate_groups` and never merged; an annotation on that ID applies to
  both copies, which is itself a signal to resolve the duplication.

## Reading the report

- `summary`: counts of assets, errors, duplicate groups, unassigned roles,
  incomplete metadata, and orphaned annotations.
- `errors`: every file that could not be inventoried, with the reason.
- `duplicate_groups`: identical content at multiple paths.
- `likely_sheets_suggestions`: heuristic guesses only (filename contains
  "sheet", or a large very wide image). A suggestion is not a
  classification; `kind` stays `unknown` until a reviewer sets it. Source
  sheets are not production-ready individual assets.
- `incomplete_metadata`: assets missing role, rights, review status, or
  provenance.
- `unpaired_day_night_groups`: only groups a reviewer explicitly declared
  with `group_id` are checked for a missing Day or Night variant. Nothing
  is paired by filename guessing.
- `orphaned_annotations`: annotation keys that matched no asset, usually
  because the file's bytes changed or it left the vault.

## CI

These tests guard a tool later batches build on, so they belong in CI next
to the existing Python suites. The workflow file itself is outside this
PR's reach (workflow changes go through Frank or Codex); add
`tools/artwork-inventory/**` to the path filters in
`.github/workflows/catalog-discovery-ci.yml` and a job mirroring `db-import`:

```yaml
  artwork-inventory:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Install lint tool
        run: pip install ruff==0.17.1
      - name: Lint
        run: ruff check tools/artwork-inventory/src tools/artwork-inventory/tests
      - name: Byte-compile
        run: python -m compileall -q tools/artwork-inventory/src tools/artwork-inventory/tests
      - name: Unit tests
        run: python -m unittest discover -s tools/artwork-inventory/tests
```

## Assumptions and limitations

- The vault is exported or copied to a local directory by a human. Drive
  authentication and downloading are out of scope for this batch, and the
  production vault is never modified.
- Supported raster formats are PNG, JPEG, GIF, WebP, and BMP, detected by
  signature. SVG and other vector or document files are reported as
  unsupported errors, not parsed.
- Alpha presence is a header fact. The GIF check scans for a Graphic
  Control Extension transparent-color flag, so a coincidental byte pattern
  in image data could report alpha where none is used; it never asserts
  transparent pixels.
- Dimensions are the stored canvas dimensions. EXIF orientation is not
  applied to JPEG dimensions in this batch.
- The manifest is an inventory and review foundation. It publishes nothing,
  assigns nothing to catalog objects, and does not change the TD-7 policy
  question, which remains Frank's decision in the companion plan.

## Handoff: proposed Figma-to-asset slot mapping for Batch 2

Batch 2 turns roles into a mapping contract. Provisional slot names for
annotations to use until that contract is reviewed, derived from the
companion plan's preview surfaces. Aspect ratios, crop, anchors, and safe
areas stay provisional until the relevant Figma frames are reviewed; frame
IDs are not a substitute for the contract.

| Proposed slot | Role | Surface |
|---|---|---|
| `beer_detail.scene` | scene | Beer detail background band |
| `beer_detail.foreground` | glassware | Beer detail glass |
| `discover_card.scene` | scene | Discover beer card background |
| `discover_card.foreground` | glassware | Discover beer card glass |
| `collection_card.scene` | scene | Collections list card art |
| `collection_detail.scene` | scene | Collection detail header |
| `collection.stamp` | collection_stamp | Designated unique stamp per collection |
| `passport.stamp` | collection_stamp | Passport badge grid, locked and earned |
| `passport.cover` | passport | Passport and profile header identity |
| `home.hero` | scene | Home hero card |
| `screen.empty_state` | screen_art | Empty and recovery states |
| `app.icon` / `app.splash` | icon / screen_art | App identity |

Resolution precedence to specify in Batch 2, per the companion plan:
published beer override, then style default, then category default, then
global role default, then bundled fallback, resolved separately for scene
and foreground, with deliberate theme fallback. Next step after this PR:
review the manifest contract, export the vault locally, run the scanner,
and annotate candidate roles and groups before any Batch 3 schema work.
