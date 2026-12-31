# C0 catalog reconciliation

31 December 2026. Read-only investigation. No harvest, database changes, imports or P3 operations. This is a partial reconciliation: historical arithmetic and the deployed batch inventory are verified, while original bundle files and detailed candidate-level overlap remain unverified.

## Counts and availability

| Historical record set | Records | Evidence |
|---|---:|---|
| Batch 2 | 702 | 190 Open Food Facts, 512 CraftCans |
| reassessment-us | 6,817 | 6,607 US-produced, 210 US-market |
| reassessment-review | 15,315 | 14,621 uncertain, 693 pair-flagged, 1 held match |
| Total | 22,834 | 22,132 reassessment records plus 702 |

The harvest arithmetic is 15,825 + 6,394 − 87 cross-source merges = 22,132. The 694 pair relationships are separate from records. These are historical figures from issue 001 and the selection strategy, not current database counts. Batch 2 historically had 15 missing breweries, leaving 687 for further review. Its 185 verified images included 15 held with those records, leaving 170 historically importable images. Those image decisions do not authorize new public use.

The documented staging location is Admin discovery_batches, discovery_candidates and discovery_candidate_pairs, with decisions, review intents and manifests in separate tables. The existing local beerpassport_dev database has zero batches, candidates, pairs, decisions, intents, manifests and catalog change requests. No imported candidate IDs or deployed decisions can be established from that empty local staging area. The Lightsail production database was subsequently queried in a read-only transaction at 20:14 UTC on 31 December. It contains one staged batch, `candidates-us-full`, source `reassessment`, with 6,817 records and bundle SHA-256 `d9de3940d08b05f1afeb219ef2f54e8dd7c6ddf1c6a95549b193648cf3a39ed0`. This is a bundle hash and differs from the historical input-file hash. The count agrees with reassessment-us. Batch 2 and reassessment-review are absent from this database's batch table, leaving 16,017 historical records not staged here.

Production contains 8 discovery decisions and 8 review intents, zero candidate pairs, zero import manifests and zero catalog change requests. No manifest-based import is evidenced. Individual decision outcomes, image-only intents, actual catalog overlap and provenance require a scoped candidate-level read. No credentials were copied.

The production catalog contains 5,894 beers, 1,339 breweries, 147 styles and 14 categories. The local development snapshot below remains a separate environment.

The selection strategy names the original operator workstream `~/workspace/workstreams/catalog-expansion-2/reassessment/` and the batch-2 `catalog-expansion-poc` workstream. The recorded hashes are:

- batch-702.json: a2ad122a0ce50b6f445537a05615d8379fb4a870706b313f28e1bc59d2f84913
- candidates-us.json: 3fac5162193fb4d79280570c1a992f08ae72e5220980cb8708269c906499f6ed
- candidates-review.json: 30d040590a4e8b6317d29efa1ab1d2caa473098bb55a45a2baba6c8711522870

These are historical input hashes, not verified bundle hashes. Targeted Drive metadata searches and workspace location checks did not locate the full original files or manifest.json + candidates.jsonl pairs. The committed Hub CSVs are baseline data, not the harvest. Ask the original operator for immutable bundles or original staged files and manifests, including the batch-2 image disposition evidence. Rebuild bundles offline with the Admin server/scripts helpers only after verifying input hashes. No ingestion is authorized here.

## Baseline and quality

| Source | Beers | Breweries | Category differs from style parent |
|---|---:|---:|---:|
| Hub concatenated Live CSVs | 5,894 | 1,339 | 64 |
| Server checkout CSVs | 5,776 | 1,413 | 5,510 |
| Local development database | 5,777 | 1,414 | 5,510 |

The earlier Evidence.md reports 2,718 brewery source rows for Server. The current checkout contains 1,413 numeric-ID rows in breweries.csv. This is a source/count discrepancy, not proof that the historical checkout had the same content. Seed logic remaps IDs, skips duplicates and adds demo data. Do not equate IDs across sources. Compare names and relationship labels as well as IDs before proposing corrections.

At 08:46 UTC the local catalog had 141 styles, 12 categories, zero beverage images, zero archived beers, zero missing brewery/style/category joins, and zero references to archived parents. All 5,777 search vectors were null. 5,771 UPCs were blank, null or zero, and four were 2147483647. The non-placeholder UPC check found one repeated group; validate GTIN check digits before using any remaining values. ASCII-normalized brewery names and brewery-ID plus beer names had zero duplicate groups, which does not exclude aliases, Unicode or cross-source matches. The local beer digest was 8338490c9bb5989c268f88b799fd6fc7 (MD5 of ordered id, name, brewery_id, last_mod, cat_id, style_id joined with pipes and newlines). This is a diagnostic digest, distinct from the import fingerprint.

The ingest checks barcode then normalized beer and brewery names. It flags collisions, retains pair references and rejects a reused slug with a different hash. Normalization is ASCII-only and loses accents and punctuation. A no-match does not establish uniqueness. Candidate keys are source-scoped within a batch. The review and manifest workflow binds selections, intent and image decisions to revisions. The deployed count check found no import manifests. Detailed decisions, image-only work and imported mappings have not yet been inspected. Legacy image requirements can block a proposed entity-only manifest. No automatic category overwrite is justified.

## Pilot recommendation

After obtaining the live read-only snapshot and original bundles, propose up to 25 batch-2 candidates with independently corroborated existing brewery IDs, unique normalized identities, validated provenance and no unresolved rivals or classification conflicts. Exclude the 15 missing-brewery records and any already imported or selected for a conflicting intent. Rank by evidence and completeness without photo weighting. This is a cohort definition, not a verified list of 25 or an import approval. Retain batch-2 priority, then US-produced and US-market evidence tiers. Never infer origin from barcode prefixes or P17 alone.

## C1/C2 gates

C1 needs a scoped catalog and staged snapshot, batch hashes, source keys and payload versions, pair endpoints including external references, decisions and actual imported mappings. Verify origin evidence and producer aliases, include archived records and peer comparisons, and label a stratified sample before claiming matching clearance. The missing original files and candidate-level deployed snapshot prevent measuring current overlap, false links or a concrete pilot.

C2 needs an approved entity-only policy and explicit manifest version, negative tests for duplicate identities, stale selections, pending pairs and inactive references, and proof of zero image writes. Preserve v1/v2 verification and recheck fingerprints under transaction locks. Refresh search vectors for inserted IDs. Reconcile BP-010 rights separately before public exposure. No production execution is authorized.

## Reproduction

Use an existing authorized development PostgreSQL connection. The following queries are read-only. The production viewer export requires owner-provided authorized access and must exclude user and credential data.

```sql
BEGIN READ ONLY;
SELECT current_database(), now();
SELECT slug, source, status, record_count, bundle_sha256 FROM discovery_batches ORDER BY slug;
SELECT count(*) FROM discovery_candidates;
SELECT count(*) FROM discovery_candidate_pairs;
SELECT count(*) FROM discovery_decisions;
SELECT count(*) FROM discovery_review_intents;
SELECT status, count(*) FROM discovery_import_manifests GROUP BY status;
SELECT status, count(*) FROM catalog_change_requests GROUP BY status;
SELECT count(*), count(*) FILTER (WHERE b.cat_id IS DISTINCT FROM s.cat_id),
       count(*) FILTER (WHERE b.search_vector IS NULL)
FROM beers b LEFT JOIN styles s ON s.id=b.style_id;
SELECT md5(string_agg(concat_ws('|',id,name,brewery_id,last_mod,cat_id,style_id), E'\n' ORDER BY id)) FROM beers;
COMMIT;
```

For the deployed export also group candidates by source, origin, hold, review and dedupe status, inspect pair statuses and both endpoints, pending intents, manifest events and imported assignments. Compare source keys and canonical payload hashes across batches and against current active and archived catalog IDs. Record the environment, timestamp, schema and canonical snapshot digest. Retain changed payload versions. Do not re-stage or import as part of reconciliation.

## Handoff

Hub documentation only. Local and deployed read-only SQL counts and CSV checks completed. No application tests were run. Next obtain the scoped candidate-level deployed snapshot and original operator bundles, then complete the C0 overlap and pilot review. No changes to application repositories or services.
