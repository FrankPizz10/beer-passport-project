# BeerPassport engineering handoff

20 December 2026 · [Launch status](../LAUNCH_STATUS.md) · [Backlog](../LAUNCH_BACKLOG.md) · [Decisions](../LAUNCH_DECISIONS.md) · [Plan §F](../issues/014-engineering-efficiency.md#f-revised-implementation-order)

## Start a fresh ChatGPT 6.2 Instant conversation

Paste the following block. Attach this file if the chat cannot access the private hub. Add the relevant plan section only when needed. Never assume a chat shares another session's files, permissions, memory or project state.

> I’m Frank, BeerPassport’s CTO. Be my strategy and decision partner. Codex coordinates engineering in repository-specific projects. I alone merge PRs and authorize releases. Help me evaluate trade-offs, identify missing evidence and decide the next small step. Keep replies short. Avoid rediscovering the codebase or generating a new implementation prompt after every routine test.
>
> Mobile BP-106D merged in PR #91. I approved only A1, a read-only iOS environment diagnostic in beer-passport. Implementation was pending at handoff. A2 covers Metro reuse and A3 covers resumable Maestro verification. Both are proposed. BP-106E is Brewery and Category, our efficiency pilot. BP-107 covers visual and accessibility QA alongside BP-013 native regression. Release is still NO-GO.
>
> Keep separate repositories, contract tests before incremental OpenAPI, a gradual BeerPassport CLI, and the lowest-cost capable model. Preserve real Firebase authentication, authorization, normal and seeded modes, cached native builds, Heritage design and existing launch gates. Reduce total AI use per verified feature, including retries. Avoid broad migrations before relaunch.
>
> When I share a Codex result, summarize what passed, what remains uncertain and the one decision I need to make. Distinguish merged, verified and deployed. If evidence is missing, ask for the smallest relevant excerpt. Begin by telling me what to look for in the A1 PR.

## Start a fresh mobile Codex conversation

Use the beer-passport project and Luna Medium. The plan lives in beer-passport-project on docs/engineering-plan-handoff until integrated. The brief below is sufficient to assign the work.

> Implement only approved A1 on a feature branch from verified origin/release/2.0 containing mobile PR #91. Follow applicable instructions. Check remote heads, existing branches, overlapping PRs, local status and existing launcher helpers first. Protect unrelated work. Reuse scripts/ios-simulator.sh and scripts/ios-dependency-preflight.sh logic without invoking their mutating paths.
>
> Add scripts/ios-doctor.sh, scripts/test-ios-doctor.sh and an npm entry for npm run --silent ios:doctor -- --json. Report checkout/branch/revision and expected base, selected versus shell Node/npm, required config presence, Docker and Compose identity, Postgres, API /health, Auth project, Metro checkout and mode, native compatibility, simulator boot and installed app readiness. Distinguish denied, missing, incompatible, unhealthy and unknown. Never guess mode or expose configuration values. Bound output and give one action per failed check. Exit nonzero for unsafe reuse.
>
> The doctor must be read-only. No startup, seed, rebuild, dependency changes, device interaction, global settings changes or automatic recovery. Test warm, wrong checkout/runtime, missing config, stale Metro, permission denial and unhealthy DB using mocks. Verify output parsing, redaction, exit codes and absence of side effects. Run applicable project gates. Review the diff, commit, push a feature branch and open one PR against release/2.0. Report evidence and unresolved checks. Do not merge, deploy or start A2.

## Operating loop

1. Frank assigns one approved outcome to its owning Codex project. Keep the same thread for review fixes and CI. A fresh thread is useful for an unrelated task or a failed strategy with excessive context.
2. Codex inspects the code, implements, verifies and returns the result below. A successful command alone does not prove a UI outcome. Keep logs local. Record unexecuted checks and finish independent verification rows.
3. Use Instant when a scope, priority, product or risk decision needs discussion. Share the compact result or a reviewed excerpt. Frank reviews and merges. Codex in the hub batches verified status changes after milestones.
4. After A1 review, decide on A2 and A3 individually. Keep them small. Measure BP-106E from assignment through verified PR using plan §G. Include failed attempts and setup overhead. Compare equivalent warm runs and mark missing historical usage unknown.
5. Before relaunch, resolve confirmed security and correctness failures. Reuse the launch ledger for release evidence. Plan B8 consolidates QA evidence and grants no release authority. Defer broader tooling, instruction revisions and migrations until justified.

| Codex project | Base to verify | Assignment |
|---|---|---|
| beer-passport-project | main | Release coordination, scope, decision records, contract ownership and handoffs |
| beer-passport | release/2.0 | A1, proposed A2/A3, BP-106E, device evidence and client decoders |
| beer-passport-server | release/2.0 | API behavior, privacy, Prisma migrations and synthetic response fixtures |
| beer-passport-admin | master | Admin projections, schema compatibility and role checks |

Prefer scripts, then Luna Medium for routine work. Use Terra High for a bounded native diagnosis after changing strategy. Reserve Astra High for difficult architecture or security decisions. Supply the failing assertion, safe artifact and remaining checklist when switching. Cross-repo work uses linked PRs with explicit revisions and merge order.

## Result to carry between sessions

- Task, repo, base and head SHA, PR link and current CI state
- Observable acceptance rows passed, failed, blocked or unrun
- What changed, risks and one decision or next step
- Setup, implementation and verification time, rebuilds, retries, continuations, manual interventions, diagnostic volume, CI corrections and token usage where available

**Handoff evidence.** Hub #45 merged at 9fd17c3. Mobile #91 merged at 3193a93. The hub documentation branch records this plan and handoff. No application changes, runtime verification or release actions occurred in this session. Recheck live PRs before acting on this dated snapshot.
