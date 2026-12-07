from __future__ import annotations

from typing import Literal
import yaml
from pydantic import BaseModel, Field

Tenet = Literal["creative", "quality", "operational"]
Layer = Literal["L0", "L1", "L2", "L3"]
Relevance = Literal["primary", "secondary", "tertiary"]
Stage = Literal["base", "probe", "composed"]
SectionId = Literal[
    "philosophy",
    "brands",
    "portfolio",
    "experience",
    "interests",
    "transmissions",
    "contact",
]
HarnessComponentId = Literal[
    "system_prompt",
    "guardrails",
    "memory",
    "skills",
    "tool_guidance",
    "scripts",
    "subagents",
    "plugins",
]

SECTION_MANIFEST: tuple[SectionId, ...] = (
    "philosophy",
    "brands",
    "portfolio",
    "experience",
    "interests",
    "transmissions",
    "contact",
)

HARNESS_COMPONENTS: tuple[HarnessComponentId, ...] = (
    "system_prompt",
    "guardrails",
    "memory",
    "skills",
    "tool_guidance",
    "scripts",
    "subagents",
    "plugins",
)

TENET_RELEVANCE_MAP: dict[SectionId, dict[Tenet, Relevance]] = {
    "philosophy": {"creative": "secondary", "quality": "primary", "operational": "secondary"},
    "brands": {"creative": "primary", "quality": "primary", "operational": "primary"},
    "portfolio": {"creative": "primary", "quality": "secondary", "operational": "secondary"},
    "experience": {"creative": "secondary", "quality": "secondary", "operational": "primary"},
    "interests": {"creative": "primary", "quality": "secondary", "operational": "tertiary"},
    "transmissions": {"creative": "secondary", "quality": "secondary", "operational": "secondary"},
    "contact": {"creative": "primary", "quality": "primary", "operational": "primary"},
}


class YamlPacketMixin(BaseModel):
    def to_yaml(self) -> str:
        return yaml.safe_dump(self.model_dump(mode="json"), sort_keys=False, allow_unicode=True)

    @classmethod
    def from_yaml(cls, raw: str):
        return cls.model_validate(yaml.safe_load(raw))


class CvBaseSnapshot(BaseModel):
    sha256: str = Field(min_length=64, max_length=64)
    source_mode: Literal["ocalui_repo", "local_wiki_fallback"]
    files_hashed: list[str]
    verified_facts_count: int
    generated_at: str


class InsightEntry(BaseModel):
    date: str
    tenet: Tenet
    section: SectionId
    layer: Layer
    question: str
    answer: str
    quality_score: float = Field(ge=0.0, le=1.0)
    validated: bool = True


class EvidencePacket(YamlPacketMixin):
    packet_type: Literal["EVIDENCE_PACKET"] = "EVIDENCE_PACKET"
    round_id: str
    cv_base_sha256: str
    tenet: Tenet
    retrieved_chunk_ids: list[str]
    active_insight_count: int


class DispatchEnvelope(YamlPacketMixin):
    packet_type: Literal["DISPATCH_ENVELOPE"] = "DISPATCH_ENVELOPE"
    round_id: str
    cv_base_sha256: str
    tenet: Tenet
    recursion_mode: Literal["parallel", "sequential"] = "parallel"
    k_budget: int = 2
    adopted_edits: list[str]


class GateReceipt(BaseModel):
    crea_pass: bool
    qa_pass: bool
    ops_pass: bool
    errors: list[str] = Field(default_factory=list)

    @property
    def all_passed(self) -> bool:
        return self.crea_pass and self.qa_pass and self.ops_pass and not self.errors


class ReceiptPacket(YamlPacketMixin):
    packet_type: Literal["RECEIPT_PACKET"] = "RECEIPT_PACKET"
    round_id: str
    cv_base_sha256: str
    tenet: Tenet
    subsections_verified: int
    magi_verdict: Literal["PASS", "REJECT"]
    library_entries_after: int


class BilingualText(BaseModel):
    en: str
    es: str


class LayerSpec(BaseModel):
    title: BilingualText
    spec: BilingualText
    token_contract: str
    reduced_motion_safe: bool = True


class StageView(BaseModel):
    headline: BilingualText
    summary: BilingualText
    evidence_cite: str
    layers: dict[Layer, LayerSpec]


class SubsectionArtifact(BaseModel):
    section_id: SectionId
    relevance: Relevance
    stages: dict[Stage, StageView]
    retrieved_chunks: list[str]
    gate_receipt: GateReceipt


class ComponentEvolution(BaseModel):
    base: str
    probe_general: str
    probe_domain: str
    composed: str


class PacketsYaml(BaseModel):
    evidence: str
    dispatch: str
    receipt: str


class TenetBundle(BaseModel):
    tenet: Tenet
    label: BilingualText
    accent_hex: str
    accent_hsl: str
    probe_signature: str
    cv_base_sha256: str
    components: dict[HarnessComponentId, ComponentEvolution]
    subsections: dict[SectionId, SubsectionArtifact]
    packets_yaml: PacketsYaml
    library_lessons: list[str]


class CreatorGamificationStats(BaseModel):
    total_insights: int
    streak_days: int
    xp: int
    tenet_coverage: dict[Tenet, int]
    unlocked_badges: list[str]


class HarnessRoundBundle(BaseModel):
    round_id: str
    generated_at: str
    cv_base_sha256: str
    source_mode: str
    files_hashed_count: int
    shared_facts_count: int
    daily_insights_count: int
    manifest_order: list[SectionId]
    creator_stats: CreatorGamificationStats
    tenets: dict[Tenet, TenetBundle]
