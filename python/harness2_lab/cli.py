from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path

from harness2_lab.daily import (
    DAILY_QUESTION_BANK,
    append_distilled_insight,
    append_raw_thought,
    compute_creator_stats,
    load_distilled_insights,
)
from harness2_lab.runner import run_tri_tenet_round
from harness2_lab.schemas import InsightEntry
from harness2_lab.snapshot import build_cv_snapshot


def main() -> None:
    parser = argparse.ArgumentParser(description="Harness² Lab — Tri-Tenet Persona Engine CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("snapshot", help="Compute deterministic SHA-256 snapshot of canonical CV base")
    sub.add_parser("questions", help="Print today's 3 daily reflection prompts (Creative, Quality, Operational)")

    add_p = sub.add_parser("record-insight", help="Capture a verbatim daily answer and distill into JSONL + wiki log")
    add_p.add_argument("--tenet", choices=["creative", "quality", "operational"], required=True)
    add_p.add_argument(
        "--section",
        choices=["philosophy", "brands", "portfolio", "experience", "interests", "transmissions", "contact"],
        required=True,
    )
    add_p.add_argument("--layer", choices=["L0", "L1", "L2", "L3"], default="L0")
    add_p.add_argument("--question", required=True)
    add_p.add_argument("--answer", required=True)
    add_p.add_argument("--score", type=float, default=0.92)

    run_p = sub.add_parser("run-round", help="Execute Sensor -> Arbitrator -> Executor -> Memory tri-tenet round")
    run_p.add_argument("--round-id", default=None)

    sub.add_parser("stats", help="Display creator gamification XP, streak, tenet balance, and badges")

    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    if args.cmd == "snapshot":
        snap = build_cv_snapshot(fallback_wiki_root=root / "wiki")
        print(f"CV Base SHA-256: {snap.sha256}")
        print(f"Source mode:     {snap.source_mode} ({len(snap.files_hashed)} files, {snap.verified_facts_count} facts)")
    elif args.cmd == "questions":
        for idx, (tenet, sec, layer, q) in enumerate(DAILY_QUESTION_BANK, start=1):
            print(f"{idx}. [{tenet.upper()} // {sec} // {layer}] {q}")
    elif args.cmd == "record-insight":
        raw_file = append_raw_thought(root / ".ustht" / "raw", today, f"{args.tenet}-{args.section}", args.answer)
        entry = InsightEntry(
            date=today,
            tenet=args.tenet,
            section=args.section,
            layer=args.layer,
            question=args.question,
            answer=args.answer,
            quality_score=args.score,
            validated=True,
        )
        jsonl_file = append_distilled_insight(
            root / "data" / "insights" / "distilled.jsonl",
            entry,
            wiki_log_path=root / "wiki" / "logs" / "maintenance-log.md",
        )
        print(f"Recorded verbatim thought -> {raw_file}")
        print(f"Distilled scored insight  -> {jsonl_file}")
    elif args.cmd == "run-round":
        bundle = run_tri_tenet_round(project_root=root, round_id=args.round_id)
        print(f"Completed {bundle.round_id} | CV SHA-256: {bundle.cv_base_sha256[:16]}...")
        print(f"Exported verified bundle -> {root / 'public' / 'data' / 'harness2-round.json'}")
    elif args.cmd == "stats":
        insights = load_distilled_insights(root / "data" / "insights" / "distilled.jsonl")
        stats = compute_creator_stats(insights)
        print(f"Creator XP:      {stats.xp}")
        print(f"Streak:          {stats.streak_days}d")
        print(f"Total Insights:  {stats.total_insights}")
        print(f"Tenet Coverage:  {stats.tenet_coverage}")
        print(f"Badges:          {', '.join(stats.unlocked_badges) if stats.unlocked_badges else 'none'}")


if __name__ == "__main__":
    main()
