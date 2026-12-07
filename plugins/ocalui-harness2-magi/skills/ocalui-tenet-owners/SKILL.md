---
name: ocalui-tenet-owners
description: "Route Harness² build, UI, QA, and modernization tasks to the owning Magi subagent (ocalui-crea, ocalu-qa, ocalui-ops) with 2x domain hierarchy and stateless Goldfish verification."
---

# Ocalui Tenet Owners — Routing & Governance

Route every repository change through the self-governing tri-tenet Magi hierarchy so the codebase practices the `/ocaluiux` + Harness² thesis directly.

## When to Use
- Trigger on cross-tenet changes affecting `src/`, `python/harness2_lab/`, `wiki/`, `plugins/`, or `docs/designs/`.
- Trigger when resolving architectural trade-offs with a stateless Goldfish Magi vote or running an EGM drift audit.

## When NOT to Use
- Do not trigger for trivial single-typo fixes that leave copy parity, tokens, and tests untouched.

## Domain Hierarchy & Tie-Breaker Rules

| Tenet | Owner Agent | Weight in Owned Tenet | Primary Build Scope |
|---|---|---|---|
| `creative` | `ocalui-crea` | **2x** (1x elsewhere) | `src/App.tsx`, `src/styles.css`, Modern Web Guidance, Interactive Portfolio hero |
| `quality` | `ocalu-qa` | **2x** (1x elsewhere) | `python/harness2_lab/gates.py`, `wiki/`, EN/ES parity, Skill-Improver, Goldfish checks |
| `operational` | `ocalui-ops` | **2x** (1x elsewhere) | `scripts/check-public-hygiene.py`, `.github/workflows/ci.yml`, `snapshot.py`, Legacy-Modernizer |

1. **Any single `HARD REJECT` red-line veto blocks merge** regardless of vote tally.
2. If no red-line veto triggers, sum weights across the three agents (`2x` for the domain owner of the touched tenet/layer, `1x` for the other two).
3. Close every decision round with a single `MAGI:` verdict line citing the checked file paths and command outputs.

## Execution Pipeline
1. **Elephant Draft:** Gather context from `wiki/` and `docs/designs/` (or `graft` repo map when indexed).
2. **Goldfish Review:** Pass only the `EVIDENCE_PACKET`, diff, and cited files to the stateless Magi agents (`ocalui-crea`, `ocalu-qa`, `ocalui-ops`).
3. **Full-Output Build:** Apply complete, stub-free edits (`full-output-enforcement`) using strangler-fig tests first (`legacy-modernizer`).
4. **Gate Verification:** Run `python3 scripts/check-public-hygiene.py`, `.venv/bin/pytest -q`, `bun run test`, and `bun run build`.
