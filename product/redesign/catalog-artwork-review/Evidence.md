# Evidence and release boundaries
Read-only snapshot, 31 Dec 2026. GitHub remote heads and recent PRs checked directly, Hub ./bp status, doctor and services checked locally. Used targeted Git, Docker, SQL and AWS CLI reads for evidence outside those commands. No service startup, migrations, imports, builds or test runs.

## Revisions inspected
- Hub main 3214811, including #65 P2. Start with decisions/004–006, decisions/009, issues/001-catalog-discovery-hub.md, LAUNCH_BACKLOG.md BP-010 and product/redesign/Heritage_Artwork_Completion_Roadmap.md. 005 still says proposed but selection PR #21 merged. Earlier PUBLISHABLE_BATCH.md reflects the old 190-only policy. Batch 2 supersedes it. Internal tier acceptance alone does not settle public release rights.
- Server staging/2.0 1d3e841 (#95), release/2.0 eceacb0 (#94). [#97](https://github.com/FrankPizz10/beer-passport-server/pull/97) open against staging at 5ebf722. Three files change avatar sizing, test and ignore rules. Old formula effectively multiplied the radius-based fit by output width / 1024 again. New fit uses master-space radius with a five-pixel allowance. PR reports 78 avatar derivatives and 102 derivative hashes, not independently reproduced. Local lifecycle files excluded per PR safety warning. Require owner handoff with reviewed tooling, rebuild, restart, restore and browser evidence. Do not copy untracked tooling or bypass review. #96 and Hub #68 also touch local infrastructure.
- Admin staging/2.0 f5206d3 (#89, includes #88 policy kit), master 87c29e7. Local Admin checkout lacks staging policy additions. Mobile release/2.0 7f0574f, H1 #115 open. Launch status predates several merges.

## Baselines are materially different
| Source | Beers | Breweries | Beer category differs from style parent |
|---|---:|---:|---:|
| Hub experiments/catalog-discovery/data/Live*.csv | 5,894 | 1,339 | 64 |
| Server data/*.csv | 5,776 | 2,718 source rows | 5,510 |
| Existing local beerpassport_dev, read-only | 5,777 | 1,414 | 5,510 |

Concatenated numbered Hub CSV parts before parsing one header. Compared each beer.cat_id with styles.cat_id by style_id. Server scripts/seed-local.js remaps source IDs, skips duplicates and adds demo data. The source already shows the discrepancy. No inference about which classification is correct. Server artwork reads both fields independently.

Local DB had zero archived or discontinued beers, zero missing brewery/style/category IDs, 5,777 null search vectors, 5,770 UPCs of '0' and four '2147483647'. All Hub beer UPCs were zero or blank. No duplicate groups on the local ASCII-normalized brewery name or (brewery ID, normalized beer name) check. This does not exclude aliases or fuzzy duplicates. Zero local discovery batches, candidates, pairs, import manifests, catalog change requests, beverage images or artwork assignments. P3 database deliberately excluded. No production count verified.

Historical Hub issue 001 reconciles 22,834 records. The named full bundles were not located in the workspace or targeted Drive filename search. Earlier experiment outputs and seed CSVs are not substitutes. Verify deployed Admin and original operator workstream before paying for or repeating extraction.

## AWS
Used explicit beerpassport-agent SSO in us-east-1. AWS MCP offered no direct resource inventory operation with selectable profile. Lightsail beerpassport-prod running, 1 GiB RAM, 2 vCPUs. Stopped recovery EC2 visible. Bucket listing includes legacy beverage images and production DB backups. No dedicated BeerPassport artwork or discovery bucket identified by name. Legacy image bucket has all four public blocks, AES256 default encryption, no versioning status returned. Object listing denied on both buckets. RDS describe denied. No conclusions about prefixes, object counts, current backups, deployed schema or actual artwork availability. No privilege changes requested.

Server src/Artwork/storage.ts supports AWS and local modes. Local private RustFS and Postgres acceptance does not establish production readiness. Keep matching, model inference and image processing off Lightsail. No additional compute, vector DB or CDN justified yet.

**After P10, prepare a separate authorization packet** per roadmap §4. Reconcile staging with release/master, migrations, schema parity and security fixes. Verify backups by isolated restore (24h RPO, 4h RTO), inventory legacy references, measure derivative sizes and requests, estimate storage/transfer cost against Hub budget. Propose private managed storage isolated from photos, scoped writer and derivative-only signing, TLS/CORS, expiry, monitoring, retention and orphan handling. Include exact commands, impact, rollback and cost for Frank before any change. Rehearse old clients and reversible feature flags, deploy compatible Server before dependent Admin/Mobile only after approval. Production imports and assignments each require fresh environment-specific approval. Preserve existing IAM, OIDC, objects and earned state.

