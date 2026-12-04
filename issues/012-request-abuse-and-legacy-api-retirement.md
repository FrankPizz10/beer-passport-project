# Request abuse protections and legacy API key retirement

Status: open — 2026-12-04

## Objective

Protect Lightsail capacity from abusive requests while keeping signed-in admins' image review and database work responsive. Retire the legacy catalog API key surface and its old seed workflow together.

## Evidence and current behavior

- The admin API source has no general request limiter; discovery image fetches have a per-reviewer rolling-hour limit. The handler counts completed audit rows before fetching, then records the attempt afterward, so concurrent requests can exceed the quota. See [discoveryImages.ts](https://github.com/FrankPizz10/beer-passport-admin/blob/master/server/src/routes/discoveryImages.ts).
- The consumer API source accepts discovery search text without an explicit length limit; page size is capped at 50. Its search runs ranked and count queries. See [discovery routes](https://github.com/FrankPizz10/beer-passport-server/blob/master/src/Routes/discovery.ts) and [search service](https://github.com/FrankPizz10/beer-passport-server/blob/master/src/Discovery/searchService.ts).
- The legacy consumer API's `/secure/api/*` authentication loads keys and synchronously hashes an invalid supplied key against eligible keys, potentially blocking the Node event loop. The consumer API was not among the containers observed on the Lightsail host; its live deployment and reachability remain unverified.
- The legacy `seed:sample` script references `PROD_API_KEY` to fetch catalog data. Startup seeding was removed and no invocation was found in reviewed workflows. The separate admin local seed uses synthetic data and should remain. Removing the legacy seed removes its option to populate a consumer development database from the live catalog.
- On 2026-12-04, Lightsail firewall inspection showed port 443 restricted to one IPv4 address, with no Lightsail load balancer. The running admin container published port 4100 to loopback. Caddy's active routing, limits, client-IP handling, and the source commit of the deployed image were not verified. Do not treat repository code as proof of deployed behavior.

## Scope and proposed implementation

1. In the admin API, atomically reserve image-fetch quota before work starts. Bound concurrent remote image fetches with a small queue, retaining a generous configurable reviewer allowance and useful retry guidance. Ensure failures and abandoned reservations have a defined recovery path. Avoid tight limits on ordinary admin writes or uploads.
2. Apply targeted, burst-tolerant limits to repeated failed authentication, and protect aggregate capacity for expensive requests. Determine real client IP only after verifying the Caddy proxy chain; reject spoofed forwarded headers. Tune thresholds from observed traffic. Do not add a new paid service.
3. Bound consumer discovery search text to a reasonable length. Review query plans on representative data and consider short-lived shared browse caching and request coalescing where beneficial. Preserve responsive discovery and normal pagination.
4. In the consumer server, retire legacy `/secure/api/*`, API-key authentication and key generation, together with `seed:sample` and its production-catalog fetch. The seed is an identified dependent; remove or replace it in the same coordinated change. Keep Firebase authentication and Firebase client configuration. Do not delete database key records or alter schema as part of this brief without a separately reviewed migration.
5. In the admin project, remove the legacy key metadata page and associated endpoint only after coordinating its removal with the server changes. Preserve the unrelated local synthetic-data seed.

## Constraints and risks

This is an implementation proposal, not authorization to deploy, change firewall or proxy settings, delete production data, or merge. Confirm the live image, Caddy configuration, any external callers, and the intended release sequence before rollout. GitHub search covers default branches and some repositories were not indexed; repository searches do not prove absence of external consumers. Avoid logging credentials and bearer tokens.

## Acceptance criteria

- Concurrent fetches cannot exceed the configured reservation budget; failed attempts have predictable accounting and recovery.
- Legitimate review and database workflows remain responsive; only failed authentication or actual resource saturation triggers targeted protection.
- Search inputs are bounded and normal discovery requests retain expected results and latency.
- Legacy endpoints, key generation, and old seed dependencies are removed together; Firebase auth and the admin synthetic seed continue to work.
- No new paid infrastructure is required. Deployment and any production settings remain separately approved.

## Verification and monitoring

Use CI and disposable databases and services: race concurrent fetch reservations, simulate failed and interrupted fetches, and verify retries. Exercise invalid authentication and spoofed forwarding headers through a replica of the actual proxy chain. Test search boundaries, representative queries, and ordinary admin review flows. Confirm legacy routes and seed are gone and Firebase auth and the admin seed still work.

Monitor failed authentication, limiter and queue rejections, fetch concurrency and wait time, event-loop delay, discovery latency, database saturation, memory and restarts. Alert on sustained errors or capacity pressure; tune limits using a baseline. Never load-test production.

## Documentation and rollout

Update affected repository runbooks and this hub when implementation is approved and completed. Inspect Caddy and the running image before finalizing deployment-specific limits. Report CI and non-production results and request separate authorization for production rollout.
