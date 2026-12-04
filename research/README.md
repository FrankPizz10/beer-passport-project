# research/

Findings from external research: data sources, licensing, hosting options, third-party services. Each record stands on its own so a future agent can re-verify it.

## Convention

- One Markdown file per research topic, named with a short slug (e.g., `image-licensing.md`, `hosting-cost-comparison.md`).
- Each record includes: date researched, question investigated, sources consulted (with URLs), key findings, limitations of the research, licensing or cost implications, and a recommendation.
- Research is not a decision. A recommendation here becomes a decision only when recorded in [../TECHNICAL_DECISIONS.md](../TECHNICAL_DECISIONS.md) or [decisions/](../decisions/).
- Re-verify before acting: licenses, prices, and API terms change. Note the date prominently.

## Index

- [image-licensing.md](image-licensing.md): beverage imagery and catalog data sources, licensing posture, and approaches to avoid (from the relaunch plan, October 2026).
- [aws-infra-audit.md](aws-infra-audit.md): read-only AWS infrastructure audit, October 11, 2026 (account 149290600858): billing, resource inventory, security posture, BeerPassport mapping.
- [aws-infra-forensics.md](aws-infra-forensics.md): forensic reconstruction of the historical BeerPassport infrastructure (Oct 11, 2026): ECS task definitions, load balancer chain, EFS-backed MySQL, DNS/TLS state, IAM roles, log retention.
- [db-schema-audit.md](db-schema-audit.md): database schema audit (Oct 12, 2026): full Prisma model inventory, 16 findings (F-1..F-16) with severity and remediation, migration hygiene, prioritized P0/P1/P2 list.


## Expo/EAS recovery research — 2026-12-04

[Recovery plan](../operations/EXPO_EAS_RECOVERY_PLAN.md): primary-source Expo/Apple research, dated source/device observations, limitations, cost considerations and recommendations. Credentials and account capabilities were not inspected; verify current CLI/image/store requirements before execution.
