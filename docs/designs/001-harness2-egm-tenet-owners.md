# Design 001: Self-Governing Harness² + EGM Tri-Tenet Architecture

Status: `active`

## Context
`ocalui-harness2-public` turns the `/ocaluiux` and Harness² thesis into a verifiable, public-record engineering repository. Instead of relying on static claims or unverified chat widgets, the repo binds:

1. **Deterministic Grounding (`CvBaseSnapshot`)**: Computes a single SHA-256 hash across the canonical career corpus (`OCALUI_SOURCE_ROOT` when configured locally, or deterministic `local_wiki_fallback` over `wiki/`).
2. **Elephant-Goldfish Model (EGM) Split**:
   - **Elephant (Context-Rich)**: `wiki/` Hybrid RAG (`BM25 + n-gram cosine RRF`), `harnesses/*/library.json`, and `docs/designs/`.
   - **Goldfish (Stateless Reviewers)**: The three Magi subagents (`ocalui-crea`, `ocalu-qa`, `ocalui-ops`) in `plugins/ocalui-harness2-magi/`, judging candidate diffs and `EVIDENCE_PACKET` / `DISPATCH_ENVELOPE` / `RECEIPT_PACKET` payloads without conversation carry-over.
3. **Domain Hierarchy**:
   - `ocalui-crea` holds **2x weight** + domain veto in `creative` (`BLOOM // CELESTIAL`).
   - `ocalu-qa` holds **2x weight** + domain veto in `quality` (`SCAN // SPECIMEN`).
   - `ocalui-ops` holds **2x weight** + domain veto in `operational` (`COMPILE // RAILS`).
   - Any `HARD REJECT` red-line veto blocks regardless of tally.

## Engineering Pillars
- **Interactive Portfolio**: 30-second Hero clarity (`OSCAR MEDINA`, shared CV SHA-256 badge, active Tenet Owner badge, `View Work` / `Contact` / `Inspect YAML & 8 Components` CTAs).
- **Modern Web Guidance**: Native `<dialog>` with `closedby="any"` + backdrop fallback, `document.startViewTransition` gated by `prefers-reduced-motion: reduce`, CSS `@container` layout, and 44px `.touch-floor` targets.
- **Legacy-Modernizer**: Incremental strangler-fig migrations (tests first, backward-compatible schemas, reversible steps).
- **Full-Output Enforcement**: Zero stub comments or placeholder omissions enforced by `scripts/check-public-hygiene.py`.

## Public-Record Security Boundary
- Tracked files never contain `.env`, API keys, `.ustht/raw/` verbatim notes, hardcoded home paths, or restricted NDA employer references.
- `scripts/check-public-hygiene.py` runs both locally and in `.github/workflows/ci.yml`.
