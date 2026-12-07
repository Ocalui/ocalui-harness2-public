import { z } from 'zod';

export const BilingualTextSchema = z.object({
  en: z.string().min(1),
  es: z.string().min(1),
});

export const LayerSpecSchema = z.object({
  title: BilingualTextSchema,
  spec: BilingualTextSchema,
  token_contract: z.string().min(1),
  reduced_motion_safe: z.boolean(),
});

export const StageViewSchema = z.object({
  headline: BilingualTextSchema,
  summary: BilingualTextSchema,
  evidence_cite: z.string().min(1),
  layers: z.object({
    L0: LayerSpecSchema,
    L1: LayerSpecSchema,
    L2: LayerSpecSchema,
    L3: LayerSpecSchema,
  }),
});

export const GateReceiptSchema = z.object({
  crea_pass: z.boolean(),
  qa_pass: z.boolean(),
  ops_pass: z.boolean(),
  errors: z.array(z.string()),
});

export const SectionIdSchema = z.enum([
  'philosophy',
  'brands',
  'portfolio',
  'experience',
  'interests',
  'transmissions',
  'contact',
]);

export const TenetSchema = z.enum(['creative', 'quality', 'operational']);
export const StageSchema = z.enum(['base', 'probe', 'composed']);
export const LayerIdSchema = z.enum(['L0', 'L1', 'L2', 'L3']);

export const SubsectionArtifactSchema = z.object({
  section_id: SectionIdSchema,
  relevance: z.enum(['primary', 'secondary', 'tertiary']),
  stages: z.object({
    base: StageViewSchema,
    probe: StageViewSchema,
    composed: StageViewSchema,
  }),
  retrieved_chunks: z.array(z.string()),
  gate_receipt: GateReceiptSchema,
});

export const ComponentEvolutionSchema = z.object({
  base: z.string(),
  probe_general: z.string(),
  probe_domain: z.string(),
  composed: z.string(),
});

export const TenetBundleSchema = z.object({
  tenet: TenetSchema,
  label: BilingualTextSchema,
  accent_hex: z.string(),
  accent_hsl: z.string(),
  probe_signature: z.string(),
  cv_base_sha256: z.string().length(64),
  components: z.record(z.string(), ComponentEvolutionSchema),
  subsections: z.object({
    philosophy: SubsectionArtifactSchema,
    brands: SubsectionArtifactSchema,
    portfolio: SubsectionArtifactSchema,
    experience: SubsectionArtifactSchema,
    interests: SubsectionArtifactSchema,
    transmissions: SubsectionArtifactSchema,
    contact: SubsectionArtifactSchema,
  }),
  packets_yaml: z.object({
    evidence: z.string(),
    dispatch: z.string(),
    receipt: z.string(),
  }),
  library_lessons: z.array(z.string()),
});

export const CreatorGamificationStatsSchema = z.object({
  total_insights: z.number(),
  streak_days: z.number(),
  xp: z.number(),
  tenet_coverage: z.object({
    creative: z.number(),
    quality: z.number(),
    operational: z.number(),
  }),
  unlocked_badges: z.array(z.string()),
});

export const HarnessRoundBundleSchema = z.object({
  round_id: z.string(),
  generated_at: z.string(),
  cv_base_sha256: z.string().length(64),
  source_mode: z.string(),
  files_hashed_count: z.number(),
  shared_facts_count: z.number(),
  daily_insights_count: z.number(),
  manifest_order: z.array(SectionIdSchema).length(7),
  creator_stats: CreatorGamificationStatsSchema,
  tenets: z.object({
    creative: TenetBundleSchema,
    quality: TenetBundleSchema,
    operational: TenetBundleSchema,
  }),
});

export type Tenet = z.infer<typeof TenetSchema>;
export type Stage = z.infer<typeof StageSchema>;
export type SectionId = z.infer<typeof SectionIdSchema>;
export type LayerId = z.infer<typeof LayerIdSchema>;
export type Lang = 'en' | 'es';
export type HarnessRoundBundle = z.infer<typeof HarnessRoundBundleSchema>;
