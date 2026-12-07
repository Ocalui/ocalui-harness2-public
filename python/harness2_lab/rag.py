from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re
import numpy as np
from rank_bm25 import BM25Okapi

from harness2_lab.schemas import InsightEntry, SECTION_MANIFEST


@dataclass(frozen=True)
class WikiChunk:
    id: str
    text: str
    section: str | None = None
    tenet: str | None = None
    source_ref: str = "wiki"


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def _ngram_vector(text: str, dim: int = 256) -> np.ndarray:
    vec = np.zeros(dim, dtype=np.float32)
    clean = re.sub(r"\s+", " ", text.lower()).strip()
    if len(clean) < 3:
        for ch in clean:
            vec[ord(ch) % dim] += 1.0
    else:
        for i in range(len(clean) - 2):
            gram = clean[i : i + 3]
            idx = (ord(gram[0]) * 313 + ord(gram[1]) * 37 + ord(gram[2])) % dim
            vec[idx] += 1.0
    norm = float(np.linalg.norm(vec))
    return vec / norm if norm > 0 else vec


class HybridRetriever:
    """Zero-cost local Hybrid RAG combining BM25Okapi + character 3-gram cosine similarity via RRF."""

    def __init__(self, chunks: list[WikiChunk]):
        if not chunks:
            raise ValueError("HybridRetriever requires at least one chunk")
        self.chunks = chunks
        self._tokens = [_tokenize(c.text) or ["empty"] for c in chunks]
        self._bm25 = BM25Okapi(self._tokens)
        self._vecs = np.vstack([_ngram_vector(c.text) for c in chunks])

    @classmethod
    def from_wiki_and_insights(
        cls,
        wiki_root: Path,
        insights: list[InsightEntry] | None = None,
    ) -> "HybridRetriever":
        chunks: list[WikiChunk] = []
        for md in sorted(wiki_root.rglob("*.md")):
            content = md.read_text(encoding="utf-8")
            sec_guess = md.stem if md.stem in SECTION_MANIFEST else None
            blocks = re.split(r"\n(?=##?\s+)", content)
            for idx, block in enumerate(blocks):
                stripped = block.strip()
                if not stripped:
                    continue
                tenet_guess: str | None = None
                lowered = stripped.lower()
                for t in ("creative", "quality", "operational"):
                    if f"**{t}:**" in lowered:
                        tenet_guess = t
                        break
                chunks.append(
                    WikiChunk(
                        id=f"{md.stem}#{idx}",
                        text=stripped,
                        section=sec_guess,
                        tenet=tenet_guess,
                        source_ref=str(md.relative_to(wiki_root)),
                    )
                )
        for idx, ins in enumerate(insights or []):
            chunks.append(
                WikiChunk(
                    id=f"insight-{ins.date}-{idx}",
                    text=f"{ins.question} {ins.answer}",
                    section=ins.section,
                    tenet=ins.tenet,
                    source_ref=f"insights/{ins.date}",
                )
            )
        return cls(chunks)

    def search(
        self,
        query: str,
        section: str | None = None,
        tenet: str | None = None,
        top_k: int = 4,
    ) -> list[WikiChunk]:
        q_tokens = _tokenize(query) or ["empty"]
        bm25_scores = self._bm25.get_scores(q_tokens)
        q_vec = _ngram_vector(query)
        cos_scores = self._vecs @ q_vec

        candidate_indices = [
            i
            for i, c in enumerate(self.chunks)
            if (section is None or c.section in (None, section))
            and (tenet is None or c.tenet in (None, tenet))
        ]
        if not candidate_indices:
            candidate_indices = list(range(len(self.chunks)))

        bm25_ranked = sorted(candidate_indices, key=lambda i: float(bm25_scores[i]), reverse=True)
        cos_ranked = sorted(candidate_indices, key=lambda i: float(cos_scores[i]), reverse=True)

        rrf: dict[int, float] = {i: 0.0 for i in candidate_indices}
        k_rrf = 20.0
        for rank, idx in enumerate(bm25_ranked):
            rrf[idx] += 1.0 / (k_rrf + rank + 1)
        for rank, idx in enumerate(cos_ranked):
            rrf[idx] += 1.0 / (k_rrf + rank + 1)
        for idx in candidate_indices:
            c = self.chunks[idx]
            if section and c.section == section:
                rrf[idx] += 0.02
            if tenet and c.tenet == tenet:
                rrf[idx] += 0.02

        top_indices = sorted(candidate_indices, key=lambda i: rrf[i], reverse=True)[:top_k]
        return [self.chunks[i] for i in top_indices]
