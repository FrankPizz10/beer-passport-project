---
name: beerpassport-mobile-workflow
description: Use when implementing or verifying BeerPassport mobile work with the project hub and local iOS simulator.
---

Read the hub and mobile AGENTS.md files, the assigned milestone and current state. Follow the hub [engineering workflow](https://github.com/FrankPizz10/beer-passport-project/blob/main/docs/ENGINEERING_WORKFLOW.md), [CLI reference](https://github.com/FrankPizz10/beer-passport-project/blob/main/docs/cli.md), and the mobile repository's current simulator guidance. Inspect the target branch and overlapping PRs.

From the hub, use `./bp status`, `./bp doctor mobile`, and `./bp services` as relevant. Resolve the mobile runtime with `./bp runtime mobile`; use `./bp exec mobile -- <command>` for targeted commands needing that runtime. Preserve lockfiles and follow the launcher preflight and ownership rules; reuse healthy services, compatible Metro and native builds.

Run focused checks during implementation and applicable broad checks before publication. Default native UI verification to iOS: group authenticated test-mode flows, then manual authentication and account-switching flows; use `./bp verify mobile --resume` and rerun affected flows after changes. Preserve Android compatibility and applicable CI; investigate native Android only when assigned and report deferral when applicable.

Review the diff and hand off the branch, PR, exact checks and evidence, deferred verification, risks and next action. Frank retains merge and production authority.
