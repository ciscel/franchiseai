# [Project Name TBD] — Deterministic Gating & Entity Resolution Bundles

> **Naming note:** this project was informally called "OKF" throughout
> development. Google Cloud independently published an unrelated,
> official "Open Knowledge Format" spec on June 12, 2026. This repo's
> *content format* now conforms to Google's real OKF v0.1 spec (see
> below) — but this project needs its own distinct name before any
> public release, to avoid confusion with Google's product. Treat any
> "OKF" references in file contents as legacy terminology pending rename.

## What this is

A collection of **knowledge bundles** — each one a real-world domain
where a decision currently relies on an informal, unverified claim
("the exam proves readiness," "the dashboard says 100%," "the site
team's projection supports the site") — reframed as an explicit,
auditable gate: a claim is checked against curated, cited reference
data, and produces one of four honest verdicts:

- **meets** — the claim is verified true
- **does-not-meet** — the claim is verified false, with the specific discrepancy
- **info-not-available** — insufficient data to verify either way (never guessed)
- **uncertain** — data exists but doesn't cleanly resolve (flagged for human review, never silently resolved)

This is a deterministic ontology + entity-resolution approach: no model
inference at runtime, only structured lookups against curated,
independently-verified reference nodes. See `docs/architecture.md`.

## Format: Google OKF v0.1 conformant

Every record in every bundle is a markdown file with YAML frontmatter
(`type` required; domain-specific fields as producer-defined keys) and a
markdown body — conformant with Google Cloud's Open Knowledge Format
v0.1 spec (github.com/GoogleCloudPlatform/knowledge-catalog). This means
any OKF-aware tool can read these bundles without custom integration.

## Bundles

| Bundle | Domain | Status |
|---|---|---|
| `bundles/construction/` | Construction PM task/compliance gating (NBC-based) | Reference implementation, validated logic |
| `bundles/customs-broker/` | CBSA exam-vs-readiness gap, mock exam engine | Working prototype, n=1 self-test |
| `bundles/building-code/` | NBC(AE) 2023 Part 9/Part 3 applicability + dwelling-type classification | Two real gates, tested, real citations |
| `bundles/drawing-audit/` | Industrial drawing/tag entity-resolution at handover | Schema + worked example |
| `bundles/site-verification/` | Franchise site-selection claim verification | Real Canadian data, live API integration drafted |
| `bundles/franchise-verification/` | Packaged $200 product: growth-claim + CSBFP underwriting verification | Real product schema, sample report, priced at validated market rate |

## Tools

- `tools/okf_validate.py` — validates a bundle's referential integrity (no dangling references, no cycles in dependency graphs)
- `tools/convert_to_okf_v01.py` — converts legacy plain-text records to conformant OKF v0.1 YAML frontmatter

## What's deferred

The HTML visualizer / browsable index — deliberately not built yet, per
project decision. Bundles are readable today as plain markdown in any
editor or on GitHub directly.

## Honesty notes carried over from development

Every bundle includes explicit confidence/verification-status fields on
its records. Nothing in this repo should be read as legally or
technically authoritative without checking the specific citation given —
several records explicitly flag themselves as needing independent
re-verification before real-world use (see individual bundle READMEs
and `verification_confidence` / `last_verified` fields).
