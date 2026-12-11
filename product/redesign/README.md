# BeerPassport product redesign

This folder is the version-controlled home for the Heritage Passport product redesign. It gathers the product plan, verified capability map, design workflow, prototype build packet, and implementation slices so they can be read directly on GitHub.

## Active frontend workflow

The CTO-approved [code-first transition audit and plan](FRONTEND_WORKFLOW_TRANSITION.md) is the active frontend workflow. It supersedes conflicting Figma-first procedures in the historical documents below while preserving product and visual decisions. The audit records its evidence limits and outstanding reconciliation work.

## Start here

1. [Product Redesign Implementation Plan](BeerPassport_Product_Redesign_Implementation_Plan.md) — goals, feature priorities, user journeys, design principles, and cost constraints.
2. [Product Truth and Core Flows](BeerPassport_Product_Truth_and_Core_Flows.md) — source-checked app capabilities, gaps, and proposed core journeys.
3. [Design and Agentic Workflow Playbook](BeerPassport_Design_and_Agentic_Workflow_Playbook.md) — decision gates and Codex/Muse collaboration.
4. [Clickable Prototype Build Packet](BeerPassport_Clickable_Prototype_Build_Packet.md) — frames, interactions, states, and prototype tooling.
5. [Implementation Work Packets](BeerPassport_Implementation_Work_Packets.md) — sequenced, bounded engineering work.
6. [Prototype Reconciliation and Agent Handoff](Heritage_Prototype_Agent_Handoff.md) — release parity audit, Heritage design execution, asset specifications, and a copy-paste agent prompt.

## Current product state

- Heritage Passport is the selected visual direction. See the transition audit for token approval conflicts and implementation evidence; do not assume old planning statuses are current.
- PR [#63](https://github.com/FrankPizz10/beer-passport/pull/63) merged to the app's `release/2.0` branch on 2026-12-07 (merge commit `4612e50d4d2e512a2970e8c061f83dc479cedbe6`).
- These documents are design and implementation planning material. They do not authorize new backend contracts, paid services, or production release.
- Keep this folder synchronized with the source Markdown in the BeerPassport planning workspace when revising the plan.

## Source and status conventions

Each document separates verified app behavior from proposals and unresolved questions. Re-check repository/API behavior and current service pricing before implementation.
