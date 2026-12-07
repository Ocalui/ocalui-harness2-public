from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path

from harness2_lab.daily import compute_creator_stats, load_distilled_insights
from harness2_lab.gates import verify_stage_view
from harness2_lab.rag import HybridRetriever
from harness2_lab.schemas import (
    BilingualText,
    ComponentEvolution,
    DispatchEnvelope,
    EvidencePacket,
    HARNESS_COMPONENTS,
    HarnessComponentId,
    HarnessRoundBundle,
    InsightEntry,
    Layer,
    LayerSpec,
    PacketsYaml,
    ReceiptPacket,
    SECTION_MANIFEST,
    SectionId,
    Stage,
    StageView,
    SubsectionArtifact,
    TENET_RELEVANCE_MAP,
    Tenet,
    TenetBundle,
)
from harness2_lab.snapshot import build_cv_snapshot

TENET_META: dict[Tenet, dict[str, object]] = {
    "creative": {
        "label": BilingualText(en="Creative", es="Creativo"),
        "accent_hex": "#C49853",
        "accent_hsl": "38 55% 55%",
        "probe_signature": "BLOOM // CELESTIAL (REST_LIFT 3.2x)",
    },
    "quality": {
        "label": BilingualText(en="Quality", es="Calidad"),
        "accent_hex": "#CFCAC4",
        "accent_hsl": "36 12% 79%",
        "probe_signature": "SCAN // SPECIMEN (REST_LIFT 6.0x)",
    },
    "operational": {
        "label": BilingualText(en="Operational", es="Operacional"),
        "accent_hex": "#3B82F6",
        "accent_hsl": "217 91% 60%",
        "probe_signature": "COMPILE // RAILS (REST_LIFT 5.0x)",
    },
}

# Base CV truth shared identically across all 3 tenets before Propose-Probe-Compose divergence.
SHARED_BASE_COPY: dict[SectionId, tuple[BilingualText, BilingualText, str]] = {
    "philosophy": (
        BilingualText(
            en="15+ years translating between Industrial Engineering, Creative Direction, and AI Quality Systems",
            es="15+ anos traduciendo entre Ingenieria Industrial, Direccion Creativa y Sistemas de Calidad IA",
        ),
        BilingualText(
            en="Canonical CV baseline: BS Industrial Engineering Cum Laude (PUCMM 3.6 GPA), Master in Urban Marketing & Innovation (CETT-UB 3.4 GPA), and Regulation AI Act Fundamentals (100%).",
            es="Base curricular canonica: Ingenieria Industrial Cum Laude (PUCMM 3.6 GPA), Master en Urban Marketing & Innovation (CETT-UB 3.4 GPA) y Regulation AI Act Fundamentals (100%).",
        ),
        "CLAIMS_LEDGER#F10,F11,F14",
    ),
    "brands": (
        BilingualText(
            en="12 enterprise and global brand accounts across 6 sectors (2008 to 2025)",
            es="12 cuentas corporativas y marcas globales en 6 sectores (2008 a 2025)",
        ),
        BilingualText(
            en="Shared roster: Coca-Cola, Pepsi, KFC, Philip Morris, 911 Energy Drink, Barcelo, Nissan, Infiniti, CND, Acropolis, Victorina, and a global social media platform at scale.",
            es="Roster compartido: Coca-Cola, Pepsi, KFC, Philip Morris, 911 Energy Drink, Barcelo, Nissan, Infiniti, CND, Acropolis, Victorina y una plataforma global de redes sociales a escala.",
        ),
        "CLAIMS_LEDGER#F1,F7,F8,C1",
    ),
    "portfolio": (
        BilingualText(
            en="Verified cross-disciplinary case archive spanning campaign impact and HITL quality operations",
            es="Archivo verificado de casos multidisciplinares entre impacto creativo y operaciones de calidad HITL",
        ),
        BilingualText(
            en="Same case facts: 911 (+185% brand growth), 1000 Historias (2.2M cases sold), Electric Paradise (15,000+ attendees, 70.6% engagement), and 85-93% weekly accuracy across ~30 coached agents.",
            es="Mismos datos verificados: 911 (+185% crecimiento de marca), 1000 Historias (2.2M cajas vendidas), Electric Paradise (15,000+ asistentes, 70.6% engagement) y 85-93% de precision semanal en ~30 agentes.",
        ),
        "CLAIMS_LEDGER#F3,C2,C11,C12,C14",
    ),
    "experience": (
        BilingualText(
            en="2007 to 2025 career spine: Barcelona Trust & Safety, Agency Strategy Direction, Supply Chain",
            es="Espina profesional 2007 a 2025: Trust & Safety en Barcelona, Direccion Estrategica y Supply Chain",
        ),
        BilingualText(
            en="TELUS Digital (2019-2025), Capital DBG (2016-2017), Leo Burnett (2012-2016), Centro Cuesta Nacional (2009-2012), Synergies (2008-2009), Datavimenca (2007-2008).",
            es="TELUS Digital (2019-2025), Capital DBG (2016-2017), Leo Burnett (2012-2016), Centro Cuesta Nacional (2009-2012), Synergies (2008-2009), Datavimenca (2007-2008).",
        ),
        "CLAIMS_LEDGER#F1,F5,F6,F7,F8,F9,F15",
    ),
    "interests": (
        BilingualText(
            en="Cultural, typographic, and systems research anchors",
            es="Anclas de investigacion cultural, tipografica y de sistemas",
        ),
        BilingualText(
            en="Shared curiosity graph linking editorial typography, algorithmic governance, and generative ASCII substrates.",
            es="Grafo compartido entre tipografia editorial, gobernanza algoritmica y sustratos generativos ASCII.",
        ),
        "SPEC_058#InterestsRescue",
    ),
    "transmissions": (
        BilingualText(
            en="Bilingual field notes on AI hiring filters, epistemic quality, and design systems",
            es="Ensayos bilingues sobre filtros de contratacion IA, calidad epistemica y sistemas de diseno",
        ),
        BilingualText(
            en="Grounded in primary research including the Stanford HAI study (3.4M applicants across 150 employers, 10% systemic rejection).",
            es="Fundamentado en fuentes primarias como el estudio de Stanford HAI (3.4M candidatos en 150 empresas, 10% de rechazo sistemico).",
        ),
        "CLAIMS_LEDGER#C22",
    ),
    "contact": (
        BilingualText(
            en="Barcelona, Spain // 15Y+ SIGNAL // Active search for AI Product, Design Engineering & Quality roles",
            es="Barcelona, Espana // 15Y+ SENAL // Busqueda activa en AI Product, Design Engineering y Calidad",
        ),
        BilingualText(
            en="Direct verification channel anchored on ClosingLockFrame with bilingual CV provenance.",
            es="Canal directo de contacto anclado en ClosingLockFrame con trazabilidad curricular bilingue.",
        ),
        "CLAIMS_LEDGER#C9,F11",
    ),
}

COMPOSED_TENET_COPY: dict[Tenet, dict[SectionId, tuple[BilingualText, BilingualText]]] = {
    "creative": {
        "philosophy": (
            BilingualText(
                en="Code-switching as creative architecture: Caribbean cultural sharpness meets editorial restraint",
                es="Code-switching como arquitectura creativa: agudeza cultural caribena con rigor editorial",
            ),
            BilingualText(
                en="Composed lens elevates typographic hierarchy and cultural tension while keeping every claim tethered to the shared ledger.",
                es="El lente compuesto eleva la jerarquia tipografica y la tension cultural manteniendo cada dato atado al ledger compartido.",
            ),
        ),
        "brands": (
            BilingualText(
                en="Pepsi // Barcelo // Nissan: cultural category plays built from insight, not templates",
                es="Pepsi // Barcelo // Nissan: jugadas culturales de categoria nacidas del insight, no de plantillas",
            ),
            BilingualText(
                en="Interactive poster reveal foregrounds creative direction across 12 iconic marks with zero visual clutter.",
                es="El revelado interactivo de carteles prioriza la direccion creativa en 12 marcas iconicas sin ruido visual.",
            ),
        ),
        "portfolio": (
            BilingualText(
                en="+185% brand growth on 911 Energy Drink & 2.2M cases sold on 1000 Historias",
                es="+185% crecimiento de marca en 911 Energy Drink y 2.2M de cajas vendidas en 1000 Historias",
            ),
            BilingualText(
                en="Creative priority sort places cultural flagship campaigns first while preserving cross-tenet HITL proof.",
                es="El orden creativo situa primero las campanas culturales insignia conservando la evidencia transversal HITL.",
            ),
        ),
        "experience": (
            BilingualText(
                en="Built Leo Burnett Santo Domingo's first social department from zero; led strategy at Capital DBG",
                es="Cree desde cero el primer departamento social de Leo Burnett Santo Domingo; lidere estrategia en Capital DBG",
            ),
            BilingualText(
                en="Frames the 15+ year timeline through creative leadership chapters backed by six years of platform quality rigor.",
                es="Enmarca 15+ anos de trayectoria desde capitulos de liderazgo creativo respaldados por seis anos de rigor en calidad.",
            ),
        ),
        "interests": (
            BilingualText(
                en="Generative ASCII kinetics, editorial grids, and pop-culture semiotics",
                es="Cinetica ASCII generativa, reticulas editoriales y semiotica de cultura pop",
            ),
            BilingualText(
                en="Primary relevance unlocks full T1+T2+T3 cultural taxonomy with CELESTIAL pointer bloom.",
                es="La relevancia primaria despliega la taxonomia cultural completa T1+T2+T3 con respuesta CELESTIAL.",
            ),
        ),
        "transmissions": (
            BilingualText(
                en="70/30 Trojan Horse dispatches: deadpan cultural critique pivoting to systems craft",
                es="Despachos Caballo de Troya 70/30: critica cultural seca que gira hacia ingenieria de sistemas",
            ),
            BilingualText(
                en="Editorial essays maintain @ocalui voice compression without sacrificing primary-source citations.",
                es="Los ensayos mantienen la compresion de voz @ocalui sin sacrificar citas de fuentes primarias.",
            ),
        ),
        "contact": (
            BilingualText(
                en="Gold-lane direct brief for Creative Director, Design Engineer & Brand Systems roles",
                es="Canal directo en registro oro para roles de Creative Director, Design Engineer y Brand Systems",
            ),
            BilingualText(
                en="Closing lock pairs portrait geometry with one-click bilingual portfolio provenance.",
                es="El cierre combina geometria editorial de retrato con verificacion bilingue instantanea.",
            ),
        ),
    },
    "quality": {
        "philosophy": (
            BilingualText(
                en="Epistemic hygiene first: every portfolio claim audited against a versioned truth ledger",
                es="Higiene epistemica primero: cada afirmacion auditada contra un ledger de verdad versionado",
            ),
            BilingualText(
                en="Primary Quality relevance anchors on Regulation AI Act Fundamentals (100%, ID AI-2026-FD77CCAF) and schema-validated outputs.",
                es="La relevancia primaria en Calidad se apoya en Regulation AI Act Fundamentals (100%, ID AI-2026-FD77CCAF) y salidas validadas.",
            ),
        ),
        "brands": (
            BilingualText(
                en="6 sectors under strict NDA & regulatory boundaries: beverage age-gates to Trust & Safety",
                es="6 sectores bajo fronteras estrictas de NDA y regulacion: desde control de edad hasta Trust & Safety",
            ),
            BilingualText(
                en="Surfaces source provenance per brand while enforcing NDA redaction on global platform operations.",
                es="Expone la fuente verificada por marca aplicando redaccion NDA sobre operaciones de plataforma global.",
            ),
        ),
        "portfolio": (
            BilingualText(
                en="85-93% weekly accuracy sustained across ~30 coached agents during platform-wide recalibration",
                es="85-93% de precision semanal sostenida en ~30 agentes durante recalibracion global de plataforma",
            ),
            BilingualText(
                en="Quality lens foregrounds KPI citation tooltips (sourceNotes) and human-in-the-loop evaluation criteria.",
                es="El lente de Calidad prioriza las citas verificables por KPI (sourceNotes) y criterios de evaluacion HITL.",
            ),
        ),
        "experience": (
            BilingualText(
                en="6 years in Barcelona Digital Trust & Safety: policy calibration, SME escalation & PIP reduction",
                es="6 anos en Barcelona en Digital Trust & Safety: calibracion de politicas, escalado SME y reduccion de PIP",
            ),
            BilingualText(
                en="Strict adherence to ledger F4/C19: reports verified PIP reduction and faster proficiency without fabricated percentages.",
                es="Cumplimiento estricto del ledger F4/C19: reporta reduccion real de PIP y curva de aprendizaje sin porcentajes inventados.",
            ),
        ),
        "interests": (
            BilingualText(
                en="Evaluation rubrics, adversarial red-teaming, and WCAG 2.2 accessibility contracts",
                es="Rubricas de evaluacion, red-teaming adversarial y contratos de accesibilidad WCAG 2.2",
            ),
            BilingualText(
                en="Secondary relevance renders T1+T2 structured specimen cards with zero-churn static end states.",
                es="La relevancia secundaria muestra tarjetas T1+T2 con estados finales estaticos sin parpadeo.",
            ),
        ),
        "transmissions": (
            BilingualText(
                en="Evidence-rail essays auditing algorithmic hiring bias (Stanford HAI: 3.4M applicants) & AI slop",
                es="Ensayos con riel de evidencia auditando sesgos de contratacion IA (Stanford HAI: 3.4M candidatos) y AI slop",
            ),
            BilingualText(
                en="Activates the monochrome signal preview rail citing exact primary datasets before opinion.",
                es="Activa el riel monocromo de senal citando conjuntos de datos primarios antes de la opinion.",
            ),
        ),
        "contact": (
            BilingualText(
                en="Specimen provenance channel for AI Quality Lead, Trust & Safety & Evaluation Engineering",
                es="Canal con sello de procedencia para AI Quality Lead, Trust & Safety e Ingenieria de Evaluacion",
            ),
            BilingualText(
                en="Exposes cryptographic CV hash and Magi QA gate pass receipt alongside direct contact.",
                es="Muestra el hash criptografico del CV y el recibo de aprobacion Magi QA junto al contacto directo.",
            ),
        ),
    },
    "operational": {
        "philosophy": (
            BilingualText(
                en="Industrial Engineering Cum Laude (3.6 GPA) applied to multi-agent harnesses and UI budgets",
                es="Ingenieria Industrial Cum Laude (3.6 GPA) aplicada a harnesses multi-agente y presupuestos UI",
            ),
            BilingualText(
                en="Treats prompts, CSS tokens, and bundle budgets (Index <= 28 kB gzip, CLS = 0.00) as deterministic production SLAs.",
                es="Trata prompts, tokens CSS y presupuestos de bundle (Index <= 28 kB gzip, CLS = 0.00) como SLAs deterministas.",
            ),
        ),
        "brands": (
            BilingualText(
                en="12/12 indexed enterprise queue cells across agency, retail, FMCG & platform operations",
                es="12/12 celdas operativas indexadas en agencia, retail, consumo masivo y operaciones de plataforma",
            ),
            BilingualText(
                en="Segmented roster bar tracks traversal state in tabular monospace across cramped 844x390 viewports.",
                es="La barra segmentada registra el estado en tipografia monoespaciada tabular incluso en viewports 844x390.",
            ),
        ),
        "portfolio": (
            BilingualText(
                en="70->80% market accuracy recovery in 3 months (vs 6 months full market) & $250K event ops",
                es="Recuperacion de precision 70->80% en 3 meses (vs 6 meses del mercado) y operacion de $250K",
            ),
            BilingualText(
                en="Operational sort prioritizes throughput recovery, HITL workflow tooling, and multi-team execution scale.",
                es="El orden operacional prioriza recuperacion de capacidad, flujos HITL y ejecucion multi-equipo a escala.",
            ),
        ),
        "experience": (
            BilingualText(
                en="[OUTPUT] Double standard daily volume at 95%+ accuracy // Supply chain & workforce foundation",
                es="[OUTPUT] Doble del volumen diario estandar al 95%+ de precision // Base en supply chain y workforce",
            ),
            BilingualText(
                en="Primary Operational relevance connects CCN procurement and Synergies workforce planning directly to AI operations.",
                es="La relevancia primaria conecta compras en CCN y planificacion en Synergies directamente con operaciones de IA.",
            ),
        ),
        "interests": (
            BilingualText(
                en="Compact T1 telemetry strip: queue theory, constraint optimization, and zero-cost local tooling",
                es="Franja compacta T1: teoria de colas, optimizacion de restricciones y herramientas locales de coste cero",
            ),
            BilingualText(
                en="Tertiary relevance compresses vertical footprint while keeping every node accessible in the DOM.",
                es="La relevancia terciaria comprime la huella vertical manteniendo cada nodo accesible en el DOM.",
            ),
        ),
        "transmissions": (
            BilingualText(
                en="Operational post-mortems on CI gate chains, worktree isolation, and recursive harness cost control",
                es="Post-mortems operativos sobre cadenas de gates CI, aislamiento en worktrees y control de coste en harnesses",
            ),
            BilingualText(
                en="Pairs executive signal callouts with reproducible CLI verification commands.",
                es="Combina alertas ejecutivas de senal con comandos reproducibles de verificacion en CLI.",
            ),
        ),
        "contact": (
            BilingualText(
                en="Coordinate-lattice dispatch for AI Operations, Technical Program & Systems Engineering roles",
                es="Despacho en reticula de coordenadas para roles de AI Operations, Technical Program e Ingenieria de Sistemas",
            ),
            BilingualText(
                en="Zero-friction conversion bar with 44px touch-floor controls and verified timezone availability (CET).",
                es="Barra de conversion sin friccion con controles touch-floor de 44px y disponibilidad verificada (CET).",
            ),
        ),
    },
}


def _build_layers(tenet: Tenet, section: SectionId, stage: Stage, probe_sig: str) -> dict[Layer, LayerSpec]:
    rel = TENET_RELEVANCE_MAP[section][tenet]
    stage_tag = {"base": "BASE", "probe": "PROBE", "composed": "COMPOSED"}[stage]
    return {
        "L0": LayerSpec(
            title=BilingualText(en="L0 Surface // Direct Semantic", es="L0 Superficie // Semantica Directa"),
            spec=BilingualText(
                en=f"[{stage_tag}] {rel.upper()} hierarchy in prose-h2 / prose-body; 100% legible without JS or motion.",
                es=f"[{stage_tag}] Jerarquia {rel.upper()} en prose-h2 / prose-body; 100% legible sin JS ni animacion.",
            ),
            token_contract="prose-h2 prose-body rounded-sm border-hairline @container",
            reduced_motion_safe=True,
        ),
        "L1": LayerSpec(
            title=BilingualText(en="L1 Signal // Interactivity", es="L1 Senal // Interactividad"),
            spec=BilingualText(
                en=f"[{stage_tag}] View Transition state morph + 44px touch-floor focus routing for {tenet}.",
                es=f"[{stage_tag}] View Transition con enrutado de foco accesible y piso tactil de 44px para {tenet}.",
            ),
            token_contract="touch-floor min-h-11 rounded-sm calc(var(--dur-moderate)*var(--motion-scale,1)) var(--ease-out-soft)",
            reduced_motion_safe=True,
        ),
        "L2": LayerSpec(
            title=BilingualText(en="L2 Substrate // Translation", es="L2 Sustrato // Traduccion"),
            spec=BilingualText(
                en=f"[{stage_tag}] {probe_sig} respecting [data-canvas-quiet] and cached resize geometry.",
                es=f"[{stage_tag}] {probe_sig} respetando [data-canvas-quiet] y geometria cacheada en resize.",
            ),
            token_contract="prose-mono-data rounded-sm [data-canvas-quiet] calc(var(--dur-fast)*var(--motion-scale,1))",
            reduced_motion_safe=True,
        ),
        "L3": LayerSpec(
            title=BilingualText(en="L3 Anomaly // Provenance Source", es="L3 Anomalia // Fuente de Procedencia"),
            spec=BilingualText(
                en=f"[{stage_tag}] Native <dialog closedby='any'> inspecting YAML packets and SHA-256 CV lineage.",
                es=f"[{stage_tag}] <dialog closedby='any'> nativo inspeccionando paquetes YAML y linaje SHA-256 del CV.",
            ),
            token_contract="prose-mono-data rounded-sm dialog-top-layer calc(var(--dur-fast)*var(--motion-scale,1))",
            reduced_motion_safe=True,
        ),
    }


def _build_components(tenet: Tenet, insight_notes: list[str]) -> dict[HarnessComponentId, ComponentEvolution]:
    note_suffix = f" + {len(insight_notes)} daily insight(s)" if insight_notes else ""
    focus = {
        "creative": "cultural tension, typographic cadence & flagship brand proof",
        "quality": "CLAIMS_LEDGER citations, NDA redaction & HITL accuracy rubrics",
        "operational": "throughput ratios, recovery velocity & CWV/viewport budgets",
    }[tenet]
    return {
        comp: ComponentEvolution(
            base="Neutral CV parser reading shared CLAIMS_LEDGER + 7-band manifest",
            probe_general=f"General clarity & token compression pass ({comp})",
            probe_domain=f"Tenet-specific specialization on {focus}",
            composed=f"Composed {tenet} {comp}: frozen CV SHA + {focus}{note_suffix}",
        )
        for comp in HARNESS_COMPONENTS
    }


def run_tri_tenet_round(
    project_root: Path,
    round_id: str | None = None,
    ocalui_root: Path | None = None,
) -> HarnessRoundBundle:
    wiki_root = project_root / "wiki"
    insights_path = project_root / "data" / "insights" / "distilled.jsonl"
    insights: list[InsightEntry] = load_distilled_insights(insights_path)

    snap = (
        build_cv_snapshot(ocalui_root=ocalui_root, fallback_wiki_root=wiki_root)
        if ocalui_root is not None
        else build_cv_snapshot(fallback_wiki_root=wiki_root)
    )
    rid = round_id or datetime.now(timezone.utc).strftime("round-%Y%m%d")
    retriever = HybridRetriever.from_wiki_and_insights(wiki_root=wiki_root, insights=insights)

    tenet_bundles: dict[Tenet, TenetBundle] = {}
    runs_dir = project_root / "runs" / rid
    runs_dir.mkdir(parents=True, exist_ok=True)

    for tenet in ("creative", "quality", "operational"):
        meta = TENET_META[tenet]
        probe_sig = str(meta["probe_signature"])
        tenet_insights = [i for i in insights if i.tenet == tenet]
        subsections: dict[SectionId, SubsectionArtifact] = {}
        all_chunk_ids: list[str] = []

        for sec in SECTION_MANIFEST:
            hits = retriever.search(query=f"{tenet} {sec} verified claims L0 L1 L2 L3", section=sec, tenet=tenet, top_k=3)
            chunk_ids = [h.id for h in hits]
            all_chunk_ids.extend(chunk_ids)

            base_h, base_s, cite = SHARED_BASE_COPY[sec]
            comp_h, comp_s = COMPOSED_TENET_COPY[tenet][sec]

            sec_insights = [i for i in tenet_insights if i.section == sec]
            if sec_insights:
                latest = sec_insights[-1]
                probe_s = BilingualText(
                    en=f"Candidate probe integrating daily insight ({latest.date}): {comp_s.en}",
                    es=f"Sonda candidata integrando insight diario ({latest.date}): {comp_s.es}",
                )
            else:
                probe_s = BilingualText(
                    en=f"Contrastive domain probe re-weighting {sec} for {tenet}: {comp_s.en}",
                    es=f"Sonda contrastiva de dominio reponderando {sec} para {tenet}: {comp_s.es}",
                )

            probe_h = BilingualText(
                en=f"[Probe // {tenet.upper()}] {comp_h.en}",
                es=f"[Sonda // {tenet.upper()}] {comp_h.es}",
            )

            stages: dict[Stage, StageView] = {
                "base": StageView(
                    headline=base_h,
                    summary=base_s,
                    evidence_cite=cite,
                    layers=_build_layers(tenet, sec, "base", probe_sig),
                ),
                "probe": StageView(
                    headline=probe_h,
                    summary=probe_s,
                    evidence_cite=f"{cite} + RAG({','.join(chunk_ids[:2])})",
                    layers=_build_layers(tenet, sec, "probe", probe_sig),
                ),
                "composed": StageView(
                    headline=comp_h,
                    summary=comp_s,
                    evidence_cite=f"{cite} // VERIFIED",
                    layers=_build_layers(tenet, sec, "composed", probe_sig),
                ),
            }

            receipt = verify_stage_view(stages["composed"])
            if not receipt.all_passed:
                raise ValueError(f"Magi gate rejected {tenet}/{sec}: {receipt.errors}")

            subsections[sec] = SubsectionArtifact(
                section_id=sec,
                relevance=TENET_RELEVANCE_MAP[sec][tenet],
                stages=stages,
                retrieved_chunks=chunk_ids,
                gate_receipt=receipt,
            )

        # Update persistent improvement library (Harness² Memory stage)
        lib_path = project_root / "harnesses" / tenet / "library.json"
        lib_path.parent.mkdir(parents=True, exist_ok=True)
        existing_lib: list[str] = (
            json.loads(lib_path.read_text(encoding="utf-8")) if lib_path.exists() else []
        )
        lesson = (
            f"{rid}: Composed 7 subsections from CV {snap.sha256[:12]} "
            f"with {len(tenet_insights)} insight(s); all 3 Magi gates PASS."
        )
        if lesson not in existing_lib:
            existing_lib.append(lesson)
        lib_path.write_text(json.dumps(existing_lib, indent=2), encoding="utf-8")

        ev_pkt = EvidencePacket(
            round_id=rid,
            cv_base_sha256=snap.sha256,
            tenet=tenet,
            retrieved_chunk_ids=sorted(set(all_chunk_ids)),
            active_insight_count=len(tenet_insights),
        )
        disp_pkt = DispatchEnvelope(
            round_id=rid,
            cv_base_sha256=snap.sha256,
            tenet=tenet,
            recursion_mode="parallel",
            k_budget=2,
            adopted_edits=[f"{c}:adopt-domain+general" for c in HARNESS_COMPONENTS],
        )
        rec_pkt = ReceiptPacket(
            round_id=rid,
            cv_base_sha256=snap.sha256,
            tenet=tenet,
            subsections_verified=len(SECTION_MANIFEST),
            magi_verdict="PASS",
            library_entries_after=len(existing_lib),
        )

        (runs_dir / f"{tenet}-evidence.yaml").write_text(ev_pkt.to_yaml(), encoding="utf-8")
        (runs_dir / f"{tenet}-dispatch.yaml").write_text(disp_pkt.to_yaml(), encoding="utf-8")
        (runs_dir / f"{tenet}-receipt.yaml").write_text(rec_pkt.to_yaml(), encoding="utf-8")

        tenet_bundles[tenet] = TenetBundle(
            tenet=tenet,
            label=meta["label"],  # type: ignore[arg-type]
            accent_hex=str(meta["accent_hex"]),
            accent_hsl=str(meta["accent_hsl"]),
            probe_signature=probe_sig,
            cv_base_sha256=snap.sha256,
            components=_build_components(tenet, [i.answer for i in tenet_insights]),
            subsections=subsections,
            packets_yaml=PacketsYaml(
                evidence=ev_pkt.to_yaml(),
                dispatch=disp_pkt.to_yaml(),
                receipt=rec_pkt.to_yaml(),
            ),
            library_lessons=existing_lib,
        )

    bundle = HarnessRoundBundle(
        round_id=rid,
        generated_at=snap.generated_at,
        cv_base_sha256=snap.sha256,
        source_mode=snap.source_mode,
        files_hashed_count=len(snap.files_hashed),
        shared_facts_count=snap.verified_facts_count,
        daily_insights_count=len(insights),
        manifest_order=list(SECTION_MANIFEST),
        creator_stats=compute_creator_stats(insights),
        tenets=tenet_bundles,
    )

    out_json = project_root / "public" / "data" / "harness2-round.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(bundle.model_dump_json(indent=2), encoding="utf-8")
    (runs_dir / "bundle.json").write_text(bundle.model_dump_json(indent=2), encoding="utf-8")
    return bundle
