# Architecture

## The core mechanism

Three components, consistent across every bundle in this repo:

1. **Deterministic ontology** — a fixed `type` vocabulary and small set
   of relationship types (`blocks`, `requires-signoff-from`,
   `requires-input-from`, `does-not-satisfy`, `mock-does-not-satisfy`).
   No probabilistic model sits between an input and a verdict.

2. **Curated reference nodes** — every fact a claim gets checked against
   is a real, cited, independently-verified record (a code citation, a
   real government dataset figure, a real API response) — never a
   fabricated or assumed value. Records without real verification say so
   explicitly (`verification_confidence: low` or `none`).

3. **Strict entity resolution** — every cross-reference (a `depends_on`,
   a citation, a tag referenced across multiple drawings) must resolve
   to an actual existing record. Dangling references and cycles are
   caught by `tools/okf_validate.py`, not silently ignored.

## Why this differs from generative/ML approaches in adjacent markets

Several real, established products occupy adjacent space (Archistar AI
PreCheck for permit compliance, Facility Grid and Turnover Ledger for
construction handover, Buxton/Placer.ai for site selection). Those use
generative AI, computer vision, or statistical modeling to *generate*
an answer. This repo's approach never generates an answer — it only
verifies a claim against real reference data, and explicitly refuses to
answer (`info-not-available` / `uncertain`) when the reference data is
insufficient or ambiguous. This is a narrower, more conservative claim
than "AI-powered compliance checking" — and that narrowness is
deliberate.

## The relationship-building sequence, by bundle

Each bundle followed the same discipline: identify a real, specific
domain where a claim currently substitutes for a verified fact, find or
build real reference data, run a small number of hand-verified test
cases before claiming the mechanism works, and document honestly what
remains unverified. See each bundle's own records for domain-specific
citations and confidence levels.
