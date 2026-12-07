from __future__ import annotations

from pathlib import Path
import shutil

from harness2_lab.daily import append_distilled_insight, append_raw_thought, compute_creator_stats
from harness2_lab.gates import verify_stage_view
from harness2_lab.rag import HybridRetriever, WikiChunk
from harness2_lab.runner import run_tri_tenet_round
from harness2_lab.schemas import (
    BilingualText,
    EvidencePacket,
    InsightEntry,
    LayerSpec,
    SECTION_MANIFEST,
    StageView,
)
from harness2_lab.snapshot import build_cv_snapshot

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_wiki_layout_and_seven_subsections():
    wiki_root = PROJECT_ROOT / "wiki"
    assert (wiki_root / "wiki.config.md").exists()
    assert (wiki_root / "sources.md").exists()
    for sec in SECTION_MANIFEST:
        assert (wiki_root / "wiki" / "subsections" / f"{sec}.md").exists()


def test_yaml_packet_roundtrip():
    pkt = EvidencePacket(
        round_id="round-test",
        cv_base_sha256="a" * 64,
        tenet="quality",
        retrieved_chunk_ids=["portfolio#0", "build-insights#1"],
        active_insight_count=2,
    )
    loaded = EvidencePacket.from_yaml(pkt.to_yaml())
    assert loaded == pkt


def test_hybrid_rag_filters_and_ranks():
    chunks = [
        WikiChunk(id="c1", text="AsciiCanvas BLOOM CELESTIAL pointer lift 3.2x", section="portfolio", tenet="creative"),
        WikiChunk(
            id="c2",
            text="Touch target floor min-h-11 44px WCAG 2.5.5 cramped 844x390",
            section="portfolio",
            tenet="operational",
        ),
    ]
    retriever = HybridRetriever(chunks)
    hits = retriever.search("44px touch target cramped viewport", section="portfolio", tenet="operational", top_k=1)
    assert hits[0].id == "c2"


def test_magi_gates_reject_em_dash_nda_and_token_violations():
    bad_layer = LayerSpec(
        title=BilingualText(en="Surface", es="Superficie"),
        spec=BilingualText(en="Built at Meta — seamless landscape", es="Hecho en Meta — fluido"),
        token_contract="text-xl rounded-lg 150ms",
        reduced_motion_safe=False,
    )
    view = StageView(
        headline=BilingualText(en="Headline — bad", es="Titular"),
        summary=BilingualText(en="Summary", es=""),
        evidence_cite="test",
        layers={"L0": bad_layer, "L1": bad_layer, "L2": bad_layer, "L3": bad_layer},
    )
    receipt = verify_stage_view(view)
    assert not receipt.crea_pass
    assert not receipt.qa_pass
    assert not receipt.ops_pass
    joined = " | ".join(receipt.errors)
    assert "em-dash" in joined
    assert "NDA" in joined
    assert "AI-slop" in joined
    assert "typeLayerBan" in joined
    assert "millisecond" in joined
    assert "touch-floor" in joined


def test_end_to_end_tri_tenet_round_shares_identical_cv_hash(tmp_path: Path):
    shutil.copytree(PROJECT_ROOT / "wiki", tmp_path / "wiki")
    append_raw_thought(tmp_path / ".ustht" / "raw", "2026-12-07", "q1", "Keep L0 deadpan and verifiable.")
    append_distilled_insight(
        tmp_path / "data" / "insights" / "distilled.jsonl",
        InsightEntry(
            date="2026-12-07",
            tenet="quality",
            section="portfolio",
            layer="L0",
            question="What proves quality authority?",
            answer="30 coached agents holding 85-93% weekly accuracy.",
            quality_score=0.95,
        ),
        wiki_log_path=tmp_path / "wiki" / "logs" / "maintenance-log.md",
    )

    bundle = run_tri_tenet_round(
        project_root=tmp_path,
        round_id="round-20261207",
        ocalui_root=tmp_path / "nonexistent-ocalui",
    )
    assert len(bundle.cv_base_sha256) == 64
    assert bundle.daily_insights_count == 1
    assert set(bundle.tenets.keys()) == {"creative", "quality", "operational"}

    for tenet_id, tb in bundle.tenets.items():
        assert tb.cv_base_sha256 == bundle.cv_base_sha256
        assert list(tb.subsections.keys()) == list(SECTION_MANIFEST)
        for sec_art in tb.subsections.values():
            assert sec_art.gate_receipt.all_passed, f"{tenet_id}/{sec_art.section_id} failed gates"
        assert "EVIDENCE_PACKET" in tb.packets_yaml.evidence
        assert "DISPATCH_ENVELOPE" in tb.packets_yaml.dispatch
        assert "RECEIPT_PACKET" in tb.packets_yaml.receipt

    assert (tmp_path / "public" / "data" / "harness2-round.json").exists()
    assert bundle.creator_stats.total_insights == 1
    assert bundle.creator_stats.xp > 0


def test_creator_gamification_stats_streaks_and_badges():
    empty = compute_creator_stats([])
    assert empty.total_insights == 0
    assert empty.streak_days == 0
    assert empty.xp == 0
    assert empty.unlocked_badges == []

    three_day_balanced = [
        InsightEntry(
            date="2026-12-05",
            tenet="creative",
            section="portfolio",
            layer="L1",
            question="Q1",
            answer="A1",
            quality_score=0.90,
        ),
        InsightEntry(
            date="2026-12-06",
            tenet="quality",
            section="experience",
            layer="L0",
            question="Q2",
            answer="A2",
            quality_score=0.92,
        ),
        InsightEntry(
            date="2026-12-07",
            tenet="operational",
            section="brands",
            layer="L2",
            question="Q3",
            answer="A3",
            quality_score=0.94,
        ),
    ]
    stats = compute_creator_stats(three_day_balanced)
    assert stats.total_insights == 3
    assert stats.streak_days == 3
    assert stats.xp == 138
    assert stats.tenet_coverage == {"creative": 1, "quality": 1, "operational": 1}
    assert set(stats.unlocked_badges) == {
        "first-thought",
        "tri-tenet-balanced",
        "streak-3d",
        "high-signal",
    }

    broken_streak = [
        InsightEntry(
            date="2026-12-01",
            tenet="creative",
            section="portfolio",
            layer="L0",
            question="Q1",
            answer="A1",
            quality_score=0.80,
        ),
        InsightEntry(
            date="2026-12-07",
            tenet="creative",
            section="portfolio",
            layer="L0",
            question="Q2",
            answer="A2",
            quality_score=0.80,
        ),
    ]
    broken_stats = compute_creator_stats(broken_streak)
    assert broken_stats.streak_days == 1
    assert broken_stats.unlocked_badges == ["first-thought"]


def test_snapshot_defaults_to_local_wiki_fallback_without_env(monkeypatch):
    monkeypatch.delenv("OCALUI_SOURCE_ROOT", raising=False)
    snap = build_cv_snapshot(fallback_wiki_root=PROJECT_ROOT / "wiki")
    assert snap.source_mode == "local_wiki_fallback"
    assert len(snap.sha256) == 64
    assert snap.verified_facts_count >= 1


def test_public_hygiene_gate_passes_repo_and_flags_violations(tmp_path: Path):
    import importlib.util

    gate_path = PROJECT_ROOT / "scripts" / "check-public-hygiene.py"
    spec = importlib.util.spec_from_file_location("check_public_hygiene", gate_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    assert mod.scan_repository(PROJECT_ROOT) == []

    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "bad.ts").write_text(
        'const p = "/' + 'Users/alice/secret";\n'
        'const x = { ' + 'dangerously' + 'SetInnerHTML: { __html: "" } };\n'
        '// ' + 'TODO: finish\n',
        encoding="utf-8",
    )
    (tmp_path / ".env").write_text("GEMINI_API_KEY=" + "AIza" + "SyDummyKey1234567890123456\n", encoding="utf-8")
    violations = mod.scan_repository(tmp_path)
    joined = " | ".join(violations)
    assert ".env" in joined
    assert "hardcoded local home path" in joined
    assert "unsafe DOM/XSS sink" in joined
    assert "banned placeholder stub" in joined

