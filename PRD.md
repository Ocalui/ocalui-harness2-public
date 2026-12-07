# PRD: Harness² Lab — Tri-Tenet Persona & Interactive Portfolio Engine

Status: `ready-for-agent`

## Problem Statement

Most AI-enabled developer and design-engineer portfolios fail the 30-second hiring-manager test in one of two ways: either they present static case studies that claim "agentic workflows" without verifiable proof, or they embed fragile live-LLM chat widgets that leak API costs, suffer cold-start latency, and rely on decorative "AI cosplay" (synthetic telemetry, glowing dashboards, unverified prose). Meanwhile, Oscar Medina's canonical career truth (15+ years spanning Industrial Engineering/Operations, Brand & Creative Direction, and Trust & Safety/Quality Systems at scale) lives across a single CV truth base, codebase contracts, and NotebookLM research notebooks, making it slow to translate daily engineering/design insights into verified, bilingual, tenet-specific portfolio expressions without risking regressions on the production site.

## Solution

**Harness² Lab** (`harness2-lab`) is an independent, local-first AI product and interactive spatial portfolio workbench built on Google Research's **Harness²** recursive agent-harnessing paradigm (*Propose → Probe → Compose* with frozen base weights/inputs).

All three portfolio tenets (**Creative**, **Quality**, and **Operational**) start from the **exact same frozen CV snapshot** (cryptographically hashed via SHA-256 from canonical claims and shared subsection data). Each day, the creator answers 3–5 focused reflection questions. Those verbatim thoughts are captured, quality-scored, indexed into a local provenance-tracked "Ocalui Brain" wiki with Hybrid RAG (BM25 + vector cosine fusion), and fed into three isolated Harness² adaptation loops mapped onto the 4-stage `/ocaluiux` Harness v2.0 protocol (`Sensor → Arbitrator → Executor → Memory`). Every candidate output must pass automated Magi red-line gates (voice/NDA/bilingual parity, typography/motion token rules, and Core Web Vitals/accessibility floors) before emitting frozen JSON/YAML artifacts.

An accompanying **zero-runtime-cost interactive spatial web app** renders these real verified artifacts: visitors can switch across the three tenets, scrub through `Base CV → Candidate Probes → Composed Harness` with native View Transitions, tilt an Antigravity 3D Z-axis stack to inspect the four translation sub-layers (`L0 Surface`, `L1 Signal`, `L2 Substrate`, `L3 Anomaly`) across all seven frozen portfolio subsections, and inspect the exact YAML provenance packets in a light-dismiss native `<dialog>`.

## User Stories

1. As the portfolio creator, I want to generate a deterministic SHA-256 snapshot of my canonical CV claims and subsection data in read-only mode, so that all three tenets demonstrably start from the exact same immutable truth base without mutating my production repository.
2. As the portfolio creator, I want to answer 3–5 daily reflection questions and have my exact verbatim wording preserved untouched, so that future agent sessions never distort or sanitize my raw intent.
3. As the portfolio creator, I want each raw daily thought distilled into a structured, quality-scored entry tagged by tenet (`creative`, `quality`, `operational`), subsection (`philosophy`, `brands`, `portfolio`, `experience`, `interests`, `transmissions`, `contact`), and translation layer (`L0`–`L3`), so that insights become retrievable engineering data.
4. As the portfolio creator, I want a local provenance-tracked markdown wiki seeded with my canonical claims and build-insight guardrails, so that domain rules and career facts live in human-readable, version-controlled documents.
5. As the Harness² Sensor stage, I want hybrid lexical + vector retrieval (BM25 + cosine RRF) filtered by subsection and tenet over the local wiki and distilled insights, so that each adaptation round receives high-precision context at zero API cost.
6. As the Harness² Sensor stage, I want to emit a typed `EVIDENCE_PACKET` in YAML containing the frozen CV hash, target subsection, target tenet, and retrieved provenance chunks, so that downstream arbitration is 100% auditable.
7. As the Harness² Arbitrator stage, I want to run contrastive *Propose → Probe → Compose* refinements across the eight editable harness components (`system_prompt`, `guardrails`, `memory`, `skills`, `tool_guidance`, `scripts`, `subagents`, `plugins`), so that each tenet evolves specialized behavior while the underlying CV truth stays fixed.
8. As the Harness² Arbitrator stage, I want to emit a typed `DISPATCH_ENVELOPE` in YAML recording general vs. domain probes and the composed winning delta, so that every harness mutation has a clear rationale.
9. As the `OcaluQA` Magi gate, I want to automatically reject any candidate copy containing em-dashes in rendered prose, banned AI-slop clichés, NDA employer leaks, or missing English/Spanish bilingual parity, so that brand voice and legal boundaries never drift.
10. As the `OcaluiCrea` Magi gate, I want to automatically reject raw ad-hoc typography classes, hardcoded millisecond motion literals, or non-standard border radii, so that visual precision and token discipline hold across every iteration.
11. As the `OcaluiOps` Magi gate, I want to verify 44px minimum touch-target floors, reduced-motion end-state fallbacks, and frozen 7-subsection manifest ordering, so that layout accessibility and structural contracts never regress.
12. As the Harness² Executor stage, I want to emit a typed `RECEIPT_PACKET` in YAML and a schema-validated JSON bundle only after all three Magi gates pass, so that the frontend never renders unverified or broken artifacts.
13. As the Harness² Memory stage, I want approved lessons appended to each tenet's persistent improvement library and the wiki maintenance log, so that tomorrow's adaptation round compounds on today's verified wins.
14. As a hiring manager visiting the interactive lab, I want to understand in under 30 seconds who Oscar is, that all three views share one cryptographic CV hash, and how each tenet translates that career into distinct value, so that I immediately recognize real AI systems competence.
15. As a hiring manager or staff engineer, I want to switch between `Creative`, `Quality`, and `Operational` tenets with smooth native View Transitions and automatic keyboard focus routing, so that I can compare how the same subsection shifts relevance (`primary`, `secondary`, `tertiary`) and voice without losing my place.
16. As a technical reviewer, I want a *Propose → Probe → Compose* contrastive scrubber on each subsection, so that I can see the exact diff between the Base CV state, Candidate Probes, and Composed Harness output in 10 seconds.
17. As a design engineer reviewing the interface, I want an interactive spatial Z-axis layer inspector (`L0 Surface`, `L1 Signal`, `L2 Substrate`, `L3 Anomaly`) built with GPU-composited 3D CSS perspective that flattens cleanly under `prefers-reduced-motion: reduce`, so that I can inspect the architectural anatomy of each subsection without decorative clutter.
18. As a bilingual visitor, I want a 44px-accessible `EN // ES` toggle that switches every rendered claim, voice note, and subsection artifact between English and Spanish at structural parity, so that I can evaluate the work in either language.
19. As a curious engineer, I want to click any provenance badge to open a native `<dialog>` with declarative light-dismiss (`closedby="any"` plus cross-browser backdrop fallback) showing the real `EVIDENCE_PACKET`, `DISPATCH_ENVELOPE`, and `RECEIPT_PACKET` YAML plus the 8-component Harness² manifest, so that I can verify zero telemetry is fabricated.
20. As a mobile or split-screen user on cramped viewports (down to `844×390`), I want components styled via CSS `@container` queries and 44px touch targets, so that every control remains legible and operable on any form factor.

## Implementation Decisions

- **Strict Decoupling & Read-Only Grounding:** `harness2-lab` operates as an independent repository and runtime. It reads canonical claims and subsection schemas from the main portfolio repository strictly in read-only mode to compute the frozen `CvBaseSnapshot` SHA-256 hash; it never writes directly to the production portfolio tree.
- **Two-Runtime Static-Artifact Boundary:** Python 3.12 (`uv`) powers the offline Harness² engine, wiki chunker, Hybrid RAG retriever, daily capture CLI, and Magi verification gates. It compiles verified rounds into a static JSON bundle consumed by a zero-backend React + TypeScript + Vite client application ($0 runtime cost, 0ms LLM latency, zero exposed credentials).
- **Shared Spine vs. Divergent Tenet Slots:** All tenets share the frozen 7-subsection manifest (`philosophy → brands → portfolio → experience → interests → transmissions → contact`) and immutable factual fields (`cv_base_sha256`, dates, organizations, verified KPI citations). Tenets diverge only across ruled slots: relevance weight (`primary` / `secondary` / `tertiary`), bilingual voice framing (`en` / `es`), `L0–L3` sub-layer specs, and the 8 Harness² component weights.
- **4-Stage Inter-Agent Packet Contract:** Internal stage boundaries exchange three strict schema-validated structures serializable to both YAML and JSON:

```ts
type Tenet = 'creative' | 'quality' | 'operational';
type Layer = 'L0' | 'L1' | 'L2' | 'L3';
type SectionId =
  | 'philosophy'
  | 'brands'
  | 'portfolio'
  | 'experience'
  | 'interests'
  | 'transmissions'
  | 'contact';

interface HarnessRoundBundle {
  roundId: string;
  generatedAt: string;
  cvBaseSha256: string;
  sharedFactsCount: number;
  dailyInsightsCount: number;
  tenets: Record<Tenet, {
    accentHsl: string;
    probeSignature: string;
    components: Record<
      'system_prompt' | 'guardrails' | 'memory' | 'skills' | 'tool_guidance' | 'scripts' | 'subagents' | 'plugins',
      { base: string; probeGeneral: string; probeDomain: string; composed: string }
    >;
    subsections: Record<SectionId, {
      relevance: 'primary' | 'secondary' | 'tertiary';
      stages: Record<'base' | 'probe' | 'composed', {
        headline: { en: string; es: string };
        summary: { en: string; es: string };
        layers: Record<Layer, { spec: string; tokenContract: string }>;
      }>;
      gateReceipt: { creaPass: boolean; qaPass: boolean; opsPass: boolean; notes: string[] };
    }>;
    packetsYaml: { evidence: string; dispatch: string; receipt: string };
  }>;
}
```

- **Antigravity Spatial Depth Without Decorative Cosplay:** Spatial Z-axis depth uses GPU-only 3D CSS (`perspective`, `translate3d`, `rotateX/rotateZ` isometric layer explosion toggle) gated behind `@media (prefers-reduced-motion: no-preference)`, paired with 1px hairline borders, `rounded-sm` geometry, monospace tabular provenance data, and zero glowing neon backdrops or synthetic metrics.
- **Modern Web Platform Primitives:** State transitions (`Tenet`, `Stage`, `Spatial Explosion`, `Language`) wrap updates in `document.startViewTransition()` with programmatic heading focus routing on completion; packet inspection uses native `<dialog closedby="any">` opened via `showModal()` with a bounding-box backdrop click fallback for Safari; card layouts adapt via CSS `container-type: inline-size` and `@container` queries.

## Testing Decisions

Good tests validate observable behavior and contract invariants at the highest possible seam rather than internal helper mechanics. We test at **two primary seams**:

1. **Engine Pipeline Seam (Python `pytest`):** Feed a canonical CV source + daily raw insights into the end-to-end Tri-Tenet runner and assert on the emitted `HarnessRoundBundle` and YAML packets:
   - Identical `cvBaseSha256` across `creative`, `quality`, and `operational`.
   - Hybrid RAG retrieval ranking accuracy across subsection/tenet metadata filters.
   - Magi red-line rejection of em-dashes (`—`), banned AI-slop words, NDA leaks (`Meta`), missing Spanish parity, hardcoded `ms` motion strings, and missing `.touch-floor` declarations.
2. **Interactive Bundle & Accessibility Seam (TypeScript `vitest` + Vite production build):** Render the application against the real Python-generated `HarnessRoundBundle` JSON and assert:
   - All 7 frozen subsections render in exact manifest order across all 3 tenets.
   - Scrubbing `Base → Probe → Composed` and toggling `EN // ES` updates rendered copy with zero em-dashes in DOM text.
   - Spatial `L0–L3` layer toggle and native `<dialog>` provenance inspector satisfy 44px touch-target classes (`touch-floor`) and aria contracts.

## Out of Scope

- Live browser-to-LLM API calls, streaming chat bots, or paid cloud vector databases in runtime production.
- Direct automated writes or force-merges into the production `ocalui` repository without an explicit human-approved PR round.
- Multi-user authentication, server-side accounts, or external analytics tracking.

## Further Notes

- Once validated as an independent workspace, any approved `RECEIPT_PACKET` diff can be promoted into `ocalui` as a standard scoped PR, or `harness2-lab` can be deployed standalone (e.g., `lab.ocalui.me`) and linked as a live AI-Product showpiece case from the main portfolio.
