# OCALUI // Harness² + EGM Public-Record Workbench

Independent, public-record AI-Product & Interactive Spatial Portfolio Workbench built on Google Research's **Harness²** (*Propose -> Probe -> Compose*), the **Elephant-Goldfish Model (EGM)**, and `/ocaluiux` (`Sensor -> Arbitrator -> Executor -> Memory`).

All three personas (**Creative**, **Quality**, **Operational**) start from the **exact same frozen CV SHA-256 snapshot** (`local_wiki_fallback` over `wiki/` by default, or optional read-only `OCALUI_SOURCE_ROOT`), ingest Hybrid RAG (`BM25 + n-gram cosine RRF`) context, pass automated Magi verification gates, and compile a zero-runtime-cost spatial `L0-L3` React + TypeScript + Vite workbench.

## Self-Governing Tenet Owners (`plugins/ocalui-harness2-magi/`)

| Tenet | Owner Subagent | Hierarchy | Probe Signature | Primary Ownership |
|---|---|---|---|---|
| `creative` | `ocalui-crea` | **2x** in `creative` | `BLOOM // CELESTIAL (REST_LIFT 3.2x)` | Interactive Portfolio hero, Modern Web Guidance, motion/type tokens |
| `quality` | `ocalu-qa` | **2x** in `quality` | `SCAN // SPECIMEN (REST_LIFT 6.0x)` | `CvBaseSnapshot` SHA-256, EN/ES parity, Skill-Improver, Goldfish reviews |
| `operational` | `ocalui-ops` | **2x** in `operational` | `COMPILE // RAILS (REST_LIFT 5.0x)` | Legacy-Modernizer migrations, 44px `.touch-floor`, CI, `check-public-hygiene.py` |

## Quickstart (Zero Secrets Required)

### 1. Public-Record Hygiene & Python Harness² Engine

```bash
cp .env.example .env
python3 scripts/check-public-hygiene.py

uv venv && source .venv/bin/activate
uv pip install -e ".[dev]"
.venv/bin/pytest -q
.venv/bin/harness2-lab snapshot
.venv/bin/harness2-lab run-round
```

### 2. Spatial `L0-L3` Web Workbench

```bash
bun install
bun run test
bun run build
bun run dev
```

### 3. Interactive 6-Lesson Gamified Course (`docs/course/`)

Open [docs/course/index.html](docs/course/index.html) locally in any browser for a zero-storage, strict-CSP 6-lesson interactive field course (flashcards, quizzes, XP, streaks, and Magi mastery badges) covering Harness², EGM, and Privacy by Design.

### 4. Optional EGM + Graft Tooling

```bash
agy plugin install https://github.com/google/elephant-goldfish-model
graft build
```
