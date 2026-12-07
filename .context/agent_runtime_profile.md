# Agent Runtime Profile

Initialized via `agent-repo-init` (`full` mode) for public-record operation with `harness2` compatibility, Elephant-Goldfish Model (EGM) stateless reviews, and self-governing `/ocaluiux` Magi tenet owners.

## Runtime Settings
- LLM setup: zero-API-cost local Hybrid RAG (`BM25 + n-gram cosine RRF`); optional `HARNESS2_*` overrides in `.env` (never committed)
- MCP enabled by default: `true`
- Swarm workflow preference: `true`
- Default sandbox mode: `local`
- Agent name: `ocalui-harness2-public`

## Self-Governing Tenet Owners (`plugins/ocalui-harness2-magi/`)
- `ocalui-crea` (`creative`, `BLOOM // CELESTIAL`, 2x hierarchy in creative): `modern-web-guidance`, `interactive-portfolio`, `full-output-enforcement`
- `ocalu-qa` (`quality`, `SCAN // SPECIMEN`, 2x hierarchy in quality): `skill-improver`, `full-output-enforcement`, Goldfish stateless verification, EN/ES parity, NDA/slop red-lines
- `ocalui-ops` (`operational`, `COMPILE // RAILS`, 2x hierarchy in operational): `legacy-modernizer`, WCAG 2.2 `.touch-floor`, CI gates, `scripts/check-public-hygiene.py`

## Harness² & EGM Protocol
- **Stages:** `Sensor -> Arbitrator -> Executor -> Memory` (`EVIDENCE_PACKET`, `DISPATCH_ENVELOPE`, `RECEIPT_PACKET`)
- **Adaptation Loop:** `Propose -> Probe -> Compose` across 8 components (`system_prompt`, `guardrails`, `memory`, `skills`, `tool_guidance`, `scripts`, `subagents`, `plugins`)
- **Frozen 7-Band Spine:** `philosophy -> brands -> portfolio -> experience -> interests -> transmissions -> contact`
- **Spatial Layers:** `L0` (Surface), `L1` (Signal), `L2` (Substrate), `L3` (Anomaly)

## Verification Commands
- Public-record hygiene scan: `python3 scripts/check-public-hygiene.py`
- Python CLI: `.venv/bin/harness2-lab snapshot | questions | record-insight | run-round`
- Python tests: `.venv/bin/pytest -q`
- Frontend tests & build: `bun run test && bun run build`
