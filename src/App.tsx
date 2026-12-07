import { useEffect, useMemo, useRef, useState } from 'react';
import rawRound from '../public/data/harness2-round.json';
import {
  HarnessRoundBundleSchema,
  type Lang,
  type LayerId,
  type SectionId,
  type Stage,
  type Tenet,
} from './schema';

const UI_COPY: Record<
  Lang,
  {
    subtitle: string;
    differentiator: string;
    stageLabels: Record<Stage, string>;
    spatialFlat: string;
    spatialExploded: string;
    inspectPackets: string;
    spineHeading: string;
    ragLabel: string;
    gatesLabel: string;
    dialogTitle: string;
    closeLabel: string;
    componentsHeading: string;
    packetsHeading: string;
    dailyCliHint: string;
    ownerPrefix: string;
    viewWorkCta: string;
    contactCta: string;
  }
> = {
  en: {
    subtitle: 'Layered System Translator // AI Product, Design Engineering & Quality Systems',
    differentiator:
      'One frozen CV truth base. Three recursive Harness² personas evolving daily through L0 to L3.',
    stageLabels: {
      base: '01 // Base CV',
      probe: '02 // Candidate Probe',
      composed: '03 // Composed Harness',
    },
    spatialFlat: '2D Flat Stack',
    spatialExploded: '3D Spatial L0-L3',
    inspectPackets: 'Inspect YAML & 8 Components',
    spineHeading: 'Frozen 7-Band Spine',
    ragLabel: 'Hybrid RAG Provenance',
    gatesLabel: 'Magi Verification',
    dialogTitle: 'Harness² Provenance & 8-Component Manifest',
    closeLabel: 'Close',
    componentsHeading: '8 Editable Harness² Components (Propose -> Probe -> Compose)',
    packetsHeading: 'Typed Inter-Agent YAML Packets (/ocaluiux v2.0)',
    dailyCliHint: 'Daily loop CLI: .venv/bin/harness2-lab questions && .venv/bin/harness2-lab run-round',
    ownerPrefix: 'Tenet Owner',
    viewWorkCta: 'View Work',
    contactCta: 'Contact',
  },
  es: {
    subtitle: 'Traductor de Sistemas en Capas // AI Product, Design Engineering y Sistemas de Calidad',
    differentiator:
      'Una unica base curricular congelada. Tres personas recursivas Harness² evolucionando a diario en L0 a L3.',
    stageLabels: {
      base: '01 // CV Base',
      probe: '02 // Sonda Candidata',
      composed: '03 // Harness Compuesto',
    },
    spatialFlat: 'Pila Plana 2D',
    spatialExploded: 'Espacial 3D L0-L3',
    inspectPackets: 'Inspeccionar YAML y 8 Componentes',
    spineHeading: 'Espina Congelada (7 Bandas)',
    ragLabel: 'Procedencia Hybrid RAG',
    gatesLabel: 'Verificacion Magi',
    dialogTitle: 'Procedencia Harness² y Manifiesto de 8 Componentes',
    closeLabel: 'Cerrar',
    componentsHeading: '8 Componentes Editables de Harness² (Propose -> Probe -> Compose)',
    packetsHeading: 'Paquetes YAML Tipados Inter-Agente (/ocaluiux v2.0)',
    dailyCliHint: 'CLI diario: .venv/bin/harness2-lab questions && .venv/bin/harness2-lab run-round',
    ownerPrefix: 'Dueno del Tenet',
    viewWorkCta: 'Ver Trabajo',
    contactCta: 'Contacto',
  },
};

const TENET_OWNER_META: Record<Tenet, { agent: string; weight: string }> = {
  creative: { agent: 'OcaluiCrea', weight: '2x' },
  quality: { agent: 'OcaluQA', weight: '2x' },
  operational: { agent: 'OcaluiOps', weight: '2x' },
};

const SECTION_LABELS: Record<SectionId, Record<Lang, string>> = {
  philosophy: { en: '01 Philosophy', es: '01 Filosofia' },
  brands: { en: '02 Brands', es: '02 Marcas' },
  portfolio: { en: '03 Portfolio', es: '03 Portafolio' },
  experience: { en: '04 Experience', es: '04 Experiencia' },
  interests: { en: '05 Interests', es: '05 Intereses' },
  transmissions: { en: '06 Transmissions', es: '06 Transmisiones' },
  contact: { en: '07 Contact', es: '07 Contacto' },
};

const LAYER_ORDER: readonly LayerId[] = ['L0', 'L1', 'L2', 'L3'];
const TENET_ORDER: readonly Tenet[] = ['creative', 'quality', 'operational'];
const STAGE_ORDER: readonly Stage[] = ['base', 'probe', 'composed'];

type DocWithVT = Document & {
  startViewTransition?: (cb: () => void) => { finished: Promise<void> };
};

export function App() {
  const bundle = useMemo(() => HarnessRoundBundleSchema.parse(rawRound), []);
  const [tenet, setTenet] = useState<Tenet>('quality');
  const [stage, setStage] = useState<Stage>('composed');
  const [section, setSection] = useState<SectionId>('portfolio');
  const [lang, setLang] = useState<Lang>('en');
  const [spatialExploded, setSpatialExploded] = useState<boolean>(true);
  const [activePacketTab, setActivePacketTab] = useState<'evidence' | 'dispatch' | 'receipt'>('evidence');
  const [visitedTenets, setVisitedTenets] = useState<Set<Tenet>>(() => new Set(['quality']));
  const [visitedStages, setVisitedStages] = useState<Set<Stage>>(() => new Set(['composed']));
  const [visitedLangs, setVisitedLangs] = useState<Set<Lang>>(() => new Set(['en']));
  const [inspectedPackets, setInspectedPackets] = useState<boolean>(false);

  const stageHeadingRef = useRef<HTMLHeadingElement | null>(null);
  const dialogRef = useRef<HTMLDialogElement | null>(null);

  // Mandatory Safari fallback for <dialog closedby="any"> (Modern Web Guidance: light-dismiss-a-dialog)
  useEffect(() => {
    const dialog = dialogRef.current;
    if (!dialog) return;
    if ('closedBy' in HTMLDialogElement.prototype) return;

    const handleBackdropClick = (event: MouseEvent) => {
      if (event.target !== dialog) return;
      const rect = dialog.getBoundingClientRect();
      const inside =
        rect.top <= event.clientY &&
        event.clientY <= rect.top + rect.height &&
        rect.left <= event.clientX &&
        event.clientX <= rect.left + rect.width;
      if (!inside) {
        dialog.close();
      }
    };

    dialog.addEventListener('click', handleBackdropClick);
    return () => dialog.removeEventListener('click', handleBackdropClick);
  }, []);

  // View Transition wrapper with reduced-motion guard and programmatic focus routing (Modern Web Guidance: same-document-transitions)
  const runViewTransition = (updateFn: () => void, focusHeading = false) => {
    const doc = document as DocWithVT;
    const prefersReducedMotion =
      typeof window !== 'undefined' &&
      typeof window.matchMedia === 'function' &&
      window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (prefersReducedMotion || typeof doc.startViewTransition !== 'function') {
      updateFn();
      if (focusHeading) {
        queueMicrotask(() => stageHeadingRef.current?.focus());
      }
      return;
    }
    const vt = doc.startViewTransition(() => {
      updateFn();
    });
    if (focusHeading) {
      vt.finished.finally(() => {
        stageHeadingRef.current?.focus();
      });
    }
  };

  const openPacketInspector = () => {
    setInspectedPackets(true);
    const dialog = dialogRef.current;
    if (!dialog) return;
    if (typeof dialog.showModal === 'function') {
      dialog.showModal();
    } else {
      dialog.setAttribute('open', '');
    }
  };

  const closePacketInspector = () => {
    const dialog = dialogRef.current;
    if (!dialog) return;
    if (typeof dialog.close === 'function') {
      dialog.close();
    } else {
      dialog.removeAttribute('open');
    }
  };

  const copy = UI_COPY[lang];
  const tenetBundle = bundle.tenets[tenet];
  const ownerMeta = TENET_OWNER_META[tenet];
  const activeSub = tenetBundle.subsections[section];
  const activeStageView = activeSub.stages[stage];

  const proofMilestones = [
    { id: 'tenets', done: visitedTenets.size === 3, label: lang === 'en' ? 'Tri-Tenet Explorer' : 'Explorador Tri-Tenet' },
    { id: 'stages', done: visitedStages.size === 3, label: lang === 'en' ? 'Harness² Scrubber' : 'Escaneo Harness²' },
    { id: 'bilingual', done: visitedLangs.size === 2, label: lang === 'en' ? 'Bilingual Auditor' : 'Auditor Bilingue' },
    { id: 'packets', done: inspectedPackets, label: lang === 'en' ? 'Goldfish Inspector' : 'Inspector Goldfish' },
  ];
  const unlockedProofs = proofMilestones.filter((m) => m.done).length;
  const visitorXp = unlockedProofs * 25;

  return (
    <div className="app-shell" data-tenet={tenet}>
      <header className="topbar">
        <div>
          <div className="prose-eyebrow">OCALUI // HARNESS² LAB // {bundle.round_id}</div>
          <h1 className="prose-display">OSCAR MEDINA</h1>
        </div>

        <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', flexWrap: 'wrap' }}>
          <span
            className="prose-mono-data rounded-sm"
            style={{
              padding: '0.45rem 0.65rem',
              border: '1px solid hsl(var(--hairline))',
              background: 'hsl(var(--surface))',
            }}
            data-testid="cv-sha-badge"
          >
            CV SHA-256: {bundle.cv_base_sha256.slice(0, 12)} ({bundle.files_hashed_count} files //{' '}
            {bundle.shared_facts_count} facts)
          </span>

          <button
            type="button"
            className="btn-outline touch-floor rounded-sm prose-eyebrow"
            onClick={() =>
              setLang((prev) => {
                const next: Lang = prev === 'en' ? 'es' : 'en';
                setVisitedLangs((s) => new Set(s).add(next));
                return next;
              })
            }
            aria-label="Toggle language EN or ES"
          >
            {lang === 'en' ? 'EN // ES' : 'ES // EN'}
          </button>
        </div>
      </header>

      <section className="hero-panel rounded-sm" aria-label="Persona Overview">
        <div className="hero-grid">
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.35rem' }}>
            <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: '0.6rem' }}>
              <span className="prose-eyebrow" style={{ color: 'hsl(var(--tenet-accent-raw))' }}>
                {tenetBundle.probe_signature}
              </span>
              <span
                data-testid="tenet-owner-badge"
                className="prose-mono-data rounded-sm"
                style={{
                  padding: '0.2rem 0.5rem',
                  border: '1px solid hsl(var(--hairline))',
                  background: 'hsl(var(--surface))',
                }}
              >
                {copy.ownerPrefix}: {ownerMeta.agent} ({ownerMeta.weight})
              </span>
            </div>
            <p className="prose-h2">{copy.subtitle}</p>
            <p className="prose-body">{copy.differentiator}</p>
          </div>

          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem', alignItems: 'center' }}>
            <button
              type="button"
              className="btn-outline touch-floor rounded-sm prose-eyebrow"
              onClick={() => runViewTransition(() => setSection('portfolio'), true)}
            >
              {copy.viewWorkCta}
            </button>
            <button
              type="button"
              className="btn-outline touch-floor rounded-sm prose-eyebrow"
              onClick={() => runViewTransition(() => setSection('contact'), true)}
            >
              {copy.contactCta}
            </button>
            <button
              type="button"
              className="btn-outline touch-floor rounded-sm prose-eyebrow"
              onClick={openPacketInspector}
            >
              {copy.inspectPackets}
            </button>
          </div>
        </div>

        <div className="controls-bar">
          <div className="segmented-group rounded-sm" role="group" aria-label="Tenet Persona Register">
            {TENET_ORDER.map((t) => (
              <button
                key={t}
                type="button"
                className="btn-control touch-floor prose-eyebrow"
                aria-pressed={tenet === t}
                onClick={() =>
                  runViewTransition(() => {
                    setTenet(t);
                    setVisitedTenets((s) => new Set(s).add(t));
                  }, true)
                }
              >
                {bundle.tenets[t].label[lang]}
              </button>
            ))}
          </div>

          <div className="segmented-group rounded-sm" role="group" aria-label="Harness2 Recursion Stage">
            {STAGE_ORDER.map((st) => (
              <button
                key={st}
                type="button"
                className="btn-control touch-floor prose-eyebrow"
                aria-pressed={stage === st}
                onClick={() =>
                  runViewTransition(() => {
                    setStage(st);
                    setVisitedStages((s) => new Set(s).add(st));
                  }, true)
                }
              >
                {copy.stageLabels[st]}
              </button>
            ))}
          </div>

          <button
            type="button"
            className="btn-outline touch-floor rounded-sm prose-eyebrow"
            aria-pressed={spatialExploded}
            onClick={() => setSpatialExploded((prev) => !prev)}
          >
            {spatialExploded ? copy.spatialExploded : copy.spatialFlat}
          </button>
        </div>

        <div
          data-testid="visitor-gamification-bar"
          className="prose-mono-data rounded-sm"
          style={{
            marginTop: '0.75rem',
            padding: '0.55rem 0.75rem',
            border: '1px solid hsl(var(--hairline))',
            background: 'hsl(var(--surface))',
            display: 'flex',
            flexWrap: 'wrap',
            justifyContent: 'space-between',
            gap: '0.5rem',
            alignItems: 'center',
          }}
        >
          <span>
            {lang === 'en' ? 'Visitor Proof' : 'Prueba Visitante'}: {visitorXp} / 100 XP ({unlockedProofs} / 4){' '}
            [{proofMilestones.map((m) => (m.done ? `[x] ${m.label}` : `[ ] ${m.label}`)).join(' · ')}]
          </span>
          <span>
            {lang === 'en' ? 'Creator Loop' : 'Ciclo Creador'}: {bundle.creator_stats.xp} XP //{' '}
            {bundle.creator_stats.streak_days}d {lang === 'en' ? 'streak' : 'racha'} //{' '}
            {bundle.creator_stats.unlocked_badges.length} {lang === 'en' ? 'badges' : 'insignias'}
          </span>
        </div>
      </section>

      <main className="workspace-container">
        <div className="workspace-grid">
          <nav className="spine-rail rounded-sm" aria-label={copy.spineHeading}>
            <div
              className="prose-eyebrow"
              style={{
                padding: '0.65rem 0.85rem',
                borderBottom: '1px solid hsl(var(--hairline))',
                color: 'hsl(var(--fg-muted))',
              }}
            >
              {copy.spineHeading}
            </div>
            {bundle.manifest_order.map((secId) => {
              const sub = tenetBundle.subsections[secId];
              return (
                <button
                  key={secId}
                  type="button"
                  className="band-tab touch-floor"
                  aria-current={section === secId}
                  onClick={() => runViewTransition(() => setSection(secId), true)}
                >
                  <span className="prose-mono-data">{SECTION_LABELS[secId][lang]}</span>
                  <span className="relevance-chip prose-eyebrow rounded-sm" data-relevance={sub.relevance}>
                    {sub.relevance}
                  </span>
                </button>
              );
            })}
          </nav>

          <article className="stage-card rounded-sm" aria-live="polite">
            <div className="cite-banner rounded-sm">
              <span className="prose-mono-data">
                {SECTION_LABELS[section][lang]} // {copy.stageLabels[stage]}
              </span>
              <span className="prose-mono-data" style={{ color: 'hsl(var(--tenet-accent-raw))' }}>
                {activeStageView.evidence_cite}
              </span>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              <h2 ref={stageHeadingRef} tabIndex={-1} className="prose-h2">
                {activeStageView.headline[lang]}
              </h2>
              <p className="prose-body">{activeStageView.summary[lang]}</p>
            </div>

            <div className="spatial-scene" data-canvas-quiet="true">
              <div
                className="layer-stack"
                data-spatial={spatialExploded ? 'exploded' : 'flat'}
                data-testid="layer-stack"
              >
                {LAYER_ORDER.map((layerId) => {
                  const layer = activeStageView.layers[layerId];
                  return (
                    <div key={layerId} className="layer-plane rounded-sm" data-layer={layerId}>
                      <div
                        style={{
                          display: 'flex',
                          flexWrap: 'wrap',
                          justifyContent: 'space-between',
                          gap: '0.5rem',
                          marginBottom: '0.3rem',
                        }}
                      >
                        <strong className="prose-eyebrow" style={{ color: 'hsl(var(--fg))' }}>
                          {layer.title[lang]}
                        </strong>
                        <code className="prose-mono-data" style={{ color: 'hsl(var(--fg-muted))' }}>
                          {layer.token_contract}
                        </code>
                      </div>
                      <p className="prose-body">{layer.spec[lang]}</p>
                    </div>
                  );
                })}
              </div>
            </div>

            <footer className="cite-banner rounded-sm">
              <span className="prose-mono-data">
                {copy.ragLabel}: {activeSub.retrieved_chunks.join(', ')}
              </span>
              <span className="prose-mono-data">
                {copy.gatesLabel}: CREA {activeSub.gate_receipt.crea_pass ? 'PASS' : 'FAIL'} // QA{' '}
                {activeSub.gate_receipt.qa_pass ? 'PASS' : 'FAIL'} // OPS{' '}
                {activeSub.gate_receipt.ops_pass ? 'PASS' : 'FAIL'}
              </span>
            </footer>
          </article>
        </div>
      </main>

      <dialog
        ref={dialogRef}
        className="packet-dialog rounded-sm"
        aria-labelledby="packet-dialog-title"
        {...({ closedby: 'any' } as Record<string, string>)}
      >
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            gap: '1rem',
            paddingBottom: '0.75rem',
            borderBottom: '1px solid hsl(var(--hairline))',
          }}
        >
          <h2 id="packet-dialog-title" className="prose-h2">
            {copy.dialogTitle} ({tenetBundle.label[lang]})
          </h2>
          <button
            type="button"
            className="btn-outline touch-floor rounded-sm prose-eyebrow"
            onClick={closePacketInspector}
          >
            {copy.closeLabel}
          </button>
        </div>

        <p className="prose-mono-data" style={{ marginTop: '0.75rem', color: 'hsl(var(--fg-muted))' }}>
          {copy.dailyCliHint}
        </p>

        <h3 className="prose-eyebrow" style={{ marginTop: '1rem' }}>
          {copy.packetsHeading}
        </h3>
        <div className="segmented-group rounded-sm" style={{ marginTop: '0.4rem' }}>
          {(['evidence', 'dispatch', 'receipt'] as const).map((pktKey) => (
            <button
              key={pktKey}
              type="button"
              className="btn-control touch-floor prose-eyebrow"
              aria-pressed={activePacketTab === pktKey}
              onClick={() => setActivePacketTab(pktKey)}
            >
              {pktKey.toUpperCase()}_PACKET
            </button>
          ))}
        </div>
        <pre className="yaml-pre prose-mono-data rounded-sm">{tenetBundle.packets_yaml[activePacketTab]}</pre>

        <h3 className="prose-eyebrow" style={{ marginTop: '1.25rem' }}>
          {copy.componentsHeading}
        </h3>
        <table className="components-table prose-mono-data">
          <thead>
            <tr>
              <th>Component</th>
              <th>Base</th>
              <th>Domain Probe</th>
              <th>Composed</th>
            </tr>
          </thead>
          <tbody>
            {Object.entries(tenetBundle.components).map(([compId, evo]) => (
              <tr key={compId}>
                <td>{compId}</td>
                <td>{evo.base}</td>
                <td>{evo.probe_domain}</td>
                <td>{evo.composed}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </dialog>
    </div>
  );
}
