from __future__ import annotations

import re
from harness2_lab.schemas import BilingualText, GateReceipt, SECTION_MANIFEST, SectionId, StageView

BANNED_SLOP_WORDS: tuple[str, ...] = (
    "delve",
    "landscape",
    "tapestry",
    "pivotal",
    "crucial",
    "robust",
    "seamless",
)

RAW_TYPOGRAPHY_RE = re.compile(r"\btext-(?:xs|sm|base|lg|xl|2xl|3xl|4xl|5xl)\b")
LITERAL_MS_RE = re.compile(r"\b\d+\s*ms\b")
BAD_RADIUS_RE = re.compile(r"\brounded-(?:md|lg|xl|2xl|3xl|full)\b")
NDA_LEAK_RE = re.compile(r"\bmeta\b", flags=re.IGNORECASE)


def verify_bilingual_copy(text: BilingualText, slot_name: str) -> list[str]:
    errors: list[str] = []
    if not text.en.strip() or not text.es.strip():
        errors.append(f"OcaluQA: missing EN/ES bilingual parity on {slot_name}")
    for lang, val in (("en", text.en), ("es", text.es)):
        if "—" in val:
            errors.append(f"OcaluQA: banned em-dash found in {slot_name}.{lang}")
        if NDA_LEAK_RE.search(val):
            errors.append(f"OcaluQA: NDA violation ('Meta') in {slot_name}.{lang}")
        lowered = val.lower()
        for word in BANNED_SLOP_WORDS:
            if re.search(rf"\b{re.escape(word)}\b", lowered):
                errors.append(f"OcaluQA: banned AI-slop token '{word}' in {slot_name}.{lang}")
    return errors


def verify_stage_view(view: StageView, manifest_order: tuple[SectionId, ...] = SECTION_MANIFEST) -> GateReceipt:
    qa_errors: list[str] = []
    crea_errors: list[str] = []
    ops_errors: list[str] = []

    qa_errors.extend(verify_bilingual_copy(view.headline, "headline"))
    qa_errors.extend(verify_bilingual_copy(view.summary, "summary"))

    if tuple(manifest_order) != SECTION_MANIFEST:
        ops_errors.append("OcaluiOps: SECTION_MANIFEST order drifted from canonical 7-band spine")

    for layer_id, layer in view.layers.items():
        qa_errors.extend(verify_bilingual_copy(layer.title, f"{layer_id}.title"))
        qa_errors.extend(verify_bilingual_copy(layer.spec, f"{layer_id}.spec"))

        contract = layer.token_contract
        if RAW_TYPOGRAPHY_RE.search(contract):
            crea_errors.append(f"OcaluiCrea: typeLayerBan violation in {layer_id} ('{contract}')")
        if LITERAL_MS_RE.search(contract):
            crea_errors.append(f"OcaluiCrea: hardcoded millisecond literal in {layer_id} ('{contract}')")
        if BAD_RADIUS_RE.search(contract):
            crea_errors.append(f"OcaluiCrea: non-rounded-sm radius in {layer_id} ('{contract}')")

        if layer_id == "L1" and "touch-floor" not in contract and "min-h-11" not in contract:
            ops_errors.append("OcaluiOps: L1 interactive signal missing 44px .touch-floor / min-h-11 contract")
        if layer_id in ("L1", "L2", "L3") and not layer.reduced_motion_safe:
            ops_errors.append(f"OcaluiOps: {layer_id} must declare reduced_motion_safe=True")

    all_errors = crea_errors + qa_errors + ops_errors
    return GateReceipt(
        crea_pass=len(crea_errors) == 0,
        qa_pass=len(qa_errors) == 0,
        ops_pass=len(ops_errors) == 0,
        errors=all_errors,
    )
