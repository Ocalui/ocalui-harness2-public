from __future__ import annotations

from pathlib import Path
from harness2_lab.schemas import InsightEntry, Layer, SectionId, Tenet

DAILY_QUESTION_BANK: tuple[tuple[Tenet, SectionId, Layer, str], ...] = (
    (
        "creative",
        "portfolio",
        "L1",
        "Which interaction cue in Portfolio best reveals brand craft in under 3 seconds without decorative motion?",
    ),
    (
        "quality",
        "experience",
        "L0",
        "Which verifiable claim from Barcelona Trust & Safety work sharpens epistemic authority today?",
    ),
    (
        "operational",
        "brands",
        "L2",
        "How should the operational queue substrate compress 15+ years across 6 sectors on cramped viewports?",
    ),
)


def append_raw_thought(raw_dir: Path, date_str: str, prompt_id: str, verbatim_answer: str) -> Path:
    """Persist verbatim user wording per @user-thoughts policy (never rewrite or translate)."""
    raw_dir.mkdir(parents=True, exist_ok=True)
    target = raw_dir / f"{date_str}.md"
    block = f"\n## {prompt_id} ({date_str})\n\n{verbatim_answer}\n"
    with target.open("a", encoding="utf-8") as fh:
        fh.write(block)
    return target


def append_distilled_insight(
    jsonl_path: Path,
    entry: InsightEntry,
    wiki_log_path: Path | None = None,
) -> Path:
    """Append quality-scored insight JSONL (@bdistill-knowledge-extraction) and log provenance (@wiki-builder)."""
    jsonl_path.parent.mkdir(parents=True, exist_ok=True)
    with jsonl_path.open("a", encoding="utf-8") as fh:
        fh.write(entry.model_dump_json() + "\n")

    if wiki_log_path is not None:
        wiki_log_path.parent.mkdir(parents=True, exist_ok=True)
        with wiki_log_path.open("a", encoding="utf-8") as log_fh:
            log_fh.write(
                f"- `{entry.date}` — Filed `{entry.tenet}` / `{entry.section}` (`{entry.layer}`) insight "
                f"(quality={entry.quality_score:.2f}).\n"
            )
    return jsonl_path


def load_distilled_insights(jsonl_path: Path) -> list[InsightEntry]:
    if not jsonl_path.exists():
        return []
    entries: list[InsightEntry] = []
    for line in jsonl_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped:
            entries.append(InsightEntry.model_validate_json(stripped))
    return entries
