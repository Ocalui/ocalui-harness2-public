# Agent Mission

**Project:** `ocalui-harness2-public` (OCALUI // Harness² + EGM Public-Record Workbench)

## Objective
Operate a public-record, local-first Harness² Tri-Tenet Portfolio Engine (`Propose -> Probe -> Compose` mapped onto `Sensor -> Arbitrator -> Executor -> Memory`) where `/ocaluiux` and three self-governing Magi subagents (`ocalui-crea`, `ocalu-qa`, `ocalui-ops`) own the build and their respective tenets with 2x domain hierarchy.

## Initial Runtime Profile
- Mode: `full`
- LLM Setup: zero-cost deterministic `local_wiki_fallback` + Hybrid RAG (`BM25 + n-gram cosine RRF`); run `/ag-setup` if configuring an external LLM endpoint
- MCP Enabled: `true`
- Swarm Preferred: `true`
- Sandbox Runtime: `local`

## Self-Governing Tenet Ownership & Pillars
- **Creative Owner (`ocalui-crea`, 2x weight in `creative`):** `interactive-portfolio` 30-second narrative, `modern-web-guidance` UI platform craft, `full-output-enforcement`.
- **Quality Owner (`ocalu-qa`, 2x weight in `quality`):** `CvBaseSnapshot` SHA-256 grounding, EN/ES bilingual parity, `skill-improver` rigor, `full-output-enforcement`, stateless Goldfish verification.
- **Operational Owner (`ocalui-ops`, 2x weight in `operational`):** `legacy-modernizer` strangler-fig upgrades, WCAG 2.2 44px `.touch-floor` floors, CI pipeline, and `scripts/check-public-hygiene.py` secret/path/NDA enforcement.

## Architecture Contract
- **Frozen Truth Spine:** `CvBaseSnapshot` SHA-256 computed via `OCALUI_SOURCE_ROOT` (optional) or deterministic `local_wiki_fallback` over `wiki/`.
- **Editable Harness² Components (8):** `system_prompt`, `guardrails`, `memory`, `skills`, `tool_guidance`, `scripts`, `subagents`, `plugins`.
- **Frozen Subsection Manifest (7):** `philosophy -> brands -> portfolio -> experience -> interests -> transmissions -> contact`.
- **EGM Review Cadence:** Elephant drafting (`wiki/`, `docs/designs/`) reviewed by stateless Goldfish Magi (`EVIDENCE_PACKET` -> `DISPATCH_ENVELOPE` -> `RECEIPT_PACKET`) plus `egm-drift-report`.
