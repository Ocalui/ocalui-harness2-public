from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
from harness2_lab.schemas import CreatorGamificationStats, InsightEntry, Layer, SectionId, Tenet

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


def compute_creator_stats(insights: list[InsightEntry]) -> CreatorGamificationStats:
    """Compute creator-loop XP, consecutive insight streak, tenet coverage, and deterministic badges."""
    total_insights = len(insights)
    xp = int(round(sum(50.0 * entry.quality_score for entry in insights)))
    coverage: dict[Tenet, int] = {"creative": 0, "quality": 0, "operational": 0}
    for entry in insights:
        coverage[entry.tenet] += 1

    unique_dates = sorted({datetime.strptime(entry.date, "%Y-%m-%d").date() for entry in insights})
    streak_days = 0
    if unique_dates:
        streak_days = 1
        cursor = unique_dates[-1]
        date_set = set(unique_dates)
        while (cursor - timedelta(days=1)) in date_set:
            streak_days += 1
            cursor = cursor - timedelta(days=1)

    badges: list[str] = []
    if total_insights >= 1:
        badges.append("first-thought")
    if all(count >= 1 for count in coverage.values()):
        badges.append("tri-tenet-balanced")
    if streak_days >= 3:
        badges.append("streak-3d")
    if total_insights >= 1 and (sum(e.quality_score for e in insights) / total_insights) >= 0.90:
        badges.append("high-signal")

    return CreatorGamificationStats(
        total_insights=total_insights,
        streak_days=streak_days,
        xp=xp,
        tenet_coverage=coverage,
        unlocked_badges=badges,
    )
