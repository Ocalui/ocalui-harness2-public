# Ocalui Harness Lab — Implementation Plan (v2: Brain Wiki + Hybrid RAG + `/ocaluiux` Harness v2.0)

> **For Agent:** Execute task-by-task using TDD and frequent commits inside the isolated lab workspace (strictly outside the production `ocalui` repo).

**Goal:** Build an isolated local `Harness²` experiment where `Creative`, `Quality`, and `Operational` start from the **same frozen CV + shared subsection schema**, ingest daily Q&A insights + local Hybrid RAG over a `@wiki-builder` "Ocalui Brain" wiki (seeded from `ocalui` canon + NotebookLM *Modern-Web-Guidance: Build Insights*), and evolve `L0–L3` proposals via the 4-stage `/ocaluiux` Harness v2.0 protocol (`Sensor → Arbitrator → Executor → Memory`).

**Architecture:**
1. **Wiki & Hybrid RAG (`@wiki-builder` + `@rag-implementation`):** Compiles `CLAIMS_LEDGER.md`, NotebookLM build insights (`a48ec2a2` + the 3 persona notebooks in `notebooklm/data/library.json`), and daily `@user-thoughts` into a provenance-tracked markdown wiki (`wiki/`), chunked by subsection/tenet and indexed with local hybrid retrieval (BM25 + vector cosine cache).
2. **Code & Shared-Field Sensor (`@graft` + `@smart-explore`):** Reads `ocalui` read-only to lock shared subsection contracts across the frozen 7-band `SECTION_MANIFEST` (`philosophy`, `brands`, `portfolio`, `experience`, `interests`, `transmissions`, `contact`) and shared fields (`TENET_RELEVANCE_MAP`, `ProjectCard` `{tenets, tenetPrimary, voice, voiceEs, kpis, sourceNotes}`, `ExperienceEntry`, `BrandMeta`, `tenetFields.ts` / `computePointerProbe`).
3. **Recursive Tri-Tenet Engine (`Harness²` × `/ocaluiux` v2.0):** Maps `Harness²` Propose–Probe–Compose onto `Sensor (EVIDENCE_PACKET) → Arbitrator (DISPATCH_ENVELOPE) → Executor (RECEIPT_PACKET) → Memory`, enforcing Magi red lines (`OcaluiCrea`, `OcaluQA`, `OcaluiOps`), `@ocalui-x` voice gates, and `modern-web-guidance` budgets (`CLS=0`, `INP<50ms`, `Index<=28kB`, `44px` `.touch-floor`, `prose-*` typeLayerBan).

**Tech Stack:** Python 3.12 (`uv`, `pytest`, `pydantic`, `pyyaml`, `rank-bm25`, `numpy`, `harness2`), `graft` CLI (read-only against `ocalui`), `modern-web-guidance` CLI, `graphify` / `claude-mem`.

---

## Verified Shared Fields & Guardrails (from `@graft` + NotebookLM `a48ec2a2`)

| Surface | Shared Spine (Frozen Across Tenets) | Per-Tenet Divergent Slots (`Creative` / `Quality` / `Operational`) |
|---|---|---|
| **Shell (`SECTION_MANIFEST`)** | `philosophy → brands → portfolio → experience → interests → transmissions → contact` | `TENET_RELEVANCE_MAP[sectionId][tenet]` (`primary: 1.0`, `secondary: 0.7`, `tertiary: 0.3` — always in DOM) |
| **Portfolio (`ProjectCard`)** | `id`, `slug`, `brand`, `year`, `role`, `kpis`, `sourceNotes`, `artifacts`, `iterations` | `tenetPrimary`, `tenets[]`, `getSortedProjectCards()`, `voice` / `voiceEs` (tenet-branched EN+ES copy) |
| **Experience & Brands** | `ExperienceEntry` (`id`, `company`, `period`, `tier`), `BrandMeta` (`agency`, `years`, `sector`, `caseId`) | Tenet chapter renderers (`ExperienceCreativeChapter` vs `WorkBand`), `useBrandsEntry` cue cadence |
| **Transmissions** | `slug`, `date`, `category`, `title`/`titleEs`, `excerpt`/`excerptEs`, `blocks`/`blocksEs` | `signal` / `signalEs` preview rail surfaced on `quality` & `operational` |
| **Substrate (`L2`)** | `FieldFn(x, y, w, h, t) -> FieldSample` (`src/lib/tenetFields.ts`), quiet zones (`[data-canvas-quiet]`) | `creativeField` (`BLOOM · CELESTIAL 3.2×`), `qualityField` (`SCAN · SPECIMEN 6.0×`), `opsField` (`COMPILE · RAILS 5.0×`) |
| **Build Insights Floors** | `CLS=0.00`, `INP<50ms`, `Index<=28kB gzip`, `min-h-11`/`.touch-floor` (`44px`), `844×390` cramped tier, `prose-*` only | `OcaluiCrea` (Gold `38 55% 55%`), `OcaluQA` (Monochrome `36`), `OcaluiOps` (Electric Blue `217 91% 60%`) |

---

## Task 1: Scaffold Experiment + Initialize `ocalui-brain` Wiki (`@wiki-builder`)

**Files:**
- Create: `pyproject.toml`
- Create: `src/ocalui_lab/__init__.py`
- Create: `wiki/wiki.config.md`
- Create: `wiki/sources.md`
- Create: `wiki/wiki/index.md`
- Create: `wiki/wiki/subsections/{philosophy,brands,portfolio,experience,interests,transmissions,contact}.md`
- Create: `wiki/wiki/guardrails/build-insights.md`
- Create: `tests/test_wiki.py`

**Step 1: Initialize isolated workspace & `uv` Python 3.12 env**

```bash
mkdir -p ocalui-harness-lab
cd ocalui-harness-lab
git init
uv venv --python 3.12 .venv
```

**Step 2: Write failing test for `@wiki-builder` layout & provenance config**

```python
# tests/test_wiki.py
from pathlib import Path

def test_wiki_layout_and_seven_subsections():
    root = Path(__file__).resolve().parents[1] / "wiki"
    assert (root / "wiki.config.md").exists()
    assert (root / "sources.md").exists()
    for sec in ("philosophy", "brands", "portfolio", "experience", "interests", "transmissions", "contact"):
        assert (root / "wiki" / "subsections" / f"{sec}.md").exists()
```

**Step 3: Create `pyproject.toml` (`pydantic`, `pyyaml`, `rank-bm25`, `numpy`, `pytest`) and scaffold `wiki/`**

- Seed `wiki/sources.md` with provenance links to `ocalui/docs/CLAIMS_LEDGER.md` and the 4 NotebookLM sources (`a48ec2a2` *Modern-Web-Guidance: Build Insights*, `d70cd480` *Identity Core*, `c972fcc5` *UI/UX Motion Specs*, `f8c85465` *Era de Operaciones*).
- Seed `wiki/wiki/guardrails/build-insights.md` with the 11 verified guardrails extracted from NotebookLM `a48ec2a2`.

**Step 4: Run test & commit**

Run: `uv pip install -e '.[dev]' && .venv/bin/pytest tests/test_wiki.py -v`
Expected: `1 passed`.

```bash
git add . && git commit -m "chore: scaffold ocalui-harness-lab and wiki-builder brain"
```

---

## Task 2: Shared-Field Schemas & Typed YAML Packets (`/ocaluiux` Harness v2.0)

**Files:**
- Create: `src/ocalui_lab/schemas.py`
- Create: `src/ocalui_lab/snapshot.py`
- Create: `tests/test_schemas.py`

**Step 1: Write failing test for `CvBaseSnapshot`, shared subsection fields, and YAML packets**

```python
# tests/test_schemas.py
from ocalui_lab.schemas import EvidencePacket, DispatchEnvelope, ReceiptPacket, TenetSubsectionDelta

def test_yaml_packet_roundtrip():
    pkt = EvidencePacket(
        cv_base_sha256="a" * 64,
        section_id="portfolio",
        tenet="quality",
        layer="L0",
        retrieved_chunks=["CLAIMS_LEDGER#C61", "build-insights#CWV"],
    )
    dumped = pkt.to_yaml()
    loaded = EvidencePacket.from_yaml(dumped)
    assert loaded == pkt
```

**Step 2: Run test to verify failure**

Run: `.venv/bin/pytest tests/test_schemas.py -v`
Expected: FAIL.

**Step 3: Implement `schemas.py` & `snapshot.py`**

- Typed models for:
  - `SectionId = Literal["philosophy", "brands", "portfolio", "experience", "interests", "transmissions", "contact"]`
  - `Tenet = Literal["creative", "quality", "operational"]`
  - `Layer = Literal["L0", "L1", "L2", "L3"]`
  - `EvidencePacket`, `DispatchEnvelope`, `ReceiptPacket` (YAML-serializable packets from NotebookLM Source `07`).
  - `CvBaseSnapshot`: read-only SHA256 snapshot of `CLAIMS_LEDGER.md` + `ocalui/src/data/*.ts` + `@graft` symbol digest.

**Step 4: Verify & commit**

Run: `.venv/bin/pytest tests/test_schemas.py -v`
Expected: `1 passed`.

```bash
git add src/ocalui_lab/schemas.py src/ocalui_lab/snapshot.py tests/test_schemas.py
git commit -m "feat: add shared-field schemas and ocaluiux v2 YAML packets"
```

---

## Task 3: Local Hybrid RAG over Wiki + Insights (`@rag-implementation`)

**Files:**
- Create: `src/ocalui_lab/rag.py`
- Create: `tests/test_rag.py`

**Step 1: Write failing test for metadata-aware chunking + hybrid BM25/vector retrieval**

```python
# tests/test_rag.py
from ocalui_lab.rag import WikiChunk, HybridRetriever

def test_hybrid_retriever_filters_and_ranks_by_section_and_tenet():
    chunks = [
        WikiChunk(id="c1", text="AsciiCanvas BLOOM CELESTIAL pointer lift 3.2x", section="portfolio", tenet="creative"),
        WikiChunk(id="c2", text="Touch target floor min-h-11 44px WCAG 2.5.5 cramped 844x390", section="portfolio", tenet="operational"),
    ]
    retriever = HybridRetriever.from_chunks(chunks)
    hits = retriever.search("44px touch target cramped viewport", tenet="operational", top_k=1)
    assert hits[0].id == "c2"
```

**Step 2: Run test to verify failure**

Run: `.venv/bin/pytest tests/test_rag.py -v`
Expected: FAIL.

**Step 3: Implement `rag.py` following `@rag-implementation` Phases 4–5**

- Markdown heading chunker over `wiki/wiki/**/*.md` and `data/insights/distilled.jsonl` carrying metadata (`section`, `tenet`, `layer`, `source_ref`).
- Hybrid scoring: `BM25Okapi` lexical score + normalized local n-gram/embedding cosine vector score (pluggable embedder with local deterministic cache so tests and offline sessions cost `$0`), with reciprocal rank fusion (RRF).

**Step 4: Verify & commit**

Run: `.venv/bin/pytest tests/test_rag.py -v`
Expected: `1 passed`.

```bash
git add src/ocalui_lab/rag.py tests/test_rag.py
git commit -m "feat: implement local hybrid RAG over ocalui-brain wiki and insights"
```

---

## Task 4: Daily Q&A Capture (`@user-thoughts`) + Scored Distillation (`@bdistill-knowledge-extraction`)

**Files:**
- Create: `src/ocalui_lab/daily.py`
- Create: `tests/test_daily.py`

**Step 1: Write failing test for verbatim `.ustht/raw` capture + wiki filing**

- Saves exact user answers to `.ustht/raw/YYYY-MM-DD.md` (`@user-thoughts`).
- Distills into `data/insights/distilled.jsonl` (`@bdistill-knowledge-extraction`) tagged with `section: SectionId`, `tenet: Tenet`, `layer: Layer`, `quality_score`.
- Appends provenance entry into `wiki/logs/maintenance-log.md` (`@wiki-builder`).

**Step 2: Implement, verify with `.venv/bin/pytest tests/test_daily.py -v`, and commit.**

---

## Task 5: Magi Red-Line & Voice/Web Gates (`OcaluiCrea` · `OcaluQA` · `OcaluiOps`)

**Files:**
- Create: `src/ocalui_lab/gates.py`
- Create: `tests/test_gates.py`

**Step 1: Write failing tests for all 3 Magi red lines**

- **`OcaluQA` (`@ocalui-x` + Copy Gate):** Rejects em-dashes (`—`), banned AI slop (`delve`, `landscape`, `tapestry`, `pivotal`, `crucial`, `robust`, `seamless`), NDA leaks (`Meta`), and missing EN/ES bilingual parity (`voice` + `voiceEs`).
- **`OcaluiCrea` (`@ocaluiux`):** Rejects raw `text-*` utilities violating `typeLayerBan` (requires `prose-*` roles), hardcoded `ms` transitions (requires `var(--dur-*) * var(--motion-scale, 1)`), and non-`rounded-sm` radii.
- **`OcaluiOps` (Build Insights `01–04`):** Enforces `min-h-11` / `.touch-floor` (`44px`), reduced-motion fallback on `L1–L3`, and frozen `SECTION_MANIFEST` order.

**Step 2: Implement `gates.py`, run `.venv/bin/pytest tests/test_gates.py -v`, and commit.**

---

## Task 6: Tri-Tenet `Harness²` Runner (`Sensor → Arbitrator → Executor → Memory`) & Graph Sync

**Files:**
- Create: `src/ocalui_lab/runner.py`
- Create: `harnesses/{creative,quality,operational}/harness.json`
- Create: `scripts/sync_knowledge.sh`
- Create: `tests/test_runner.py`

**Step 1: Write failing end-to-end test for a daily Tri-Tenet round**

- Verifies **Sensor** queries Hybrid RAG + `cv-base.json` SHA and emits 3 `EVIDENCE_PACKET.yaml` files (one per tenet, identical `cv_base_sha256`).
- Verifies **Arbitrator** runs `Harness²` Propose–Probe–Compose over the 8 harness components (`system_prompt`, `guardrails`, `memory`, `skills`, `tool_guidance`, `scripts`, `subagents`, `plugins`) and emits `DISPATCH_ENVELOPE.yaml`.
- Verifies **Executor** validates candidate `L0–L3` subsection diffs against `gates.py` and emits `RECEIPT_PACKET.yaml` (ready to translate into a PR brief for `ocalui`).
- Verifies **Memory** updates each tenet's persistent `Harness²` library + `scripts/sync_knowledge.sh` hooks for `@graft` (read-only blast-radius check via `graft callers <sym> --depth 2`), `@graphify`, `@knowledge-agent` (`claude-mem`), `modern-web-guidance search`, and `@notion-knowledge-capture`.

**Step 2: Implement, run full `.venv/bin/pytest -v`, and commit.**
