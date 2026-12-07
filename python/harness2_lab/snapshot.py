from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import os
from pathlib import Path
import re

from harness2_lab.schemas import CvBaseSnapshot


def resolve_ocalui_root(explicit: Path | None = None) -> Path | None:
    """Resolve optional read-only canonical CV source root from explicit arg or env."""
    if explicit is not None:
        return explicit
    env_val = os.environ.get("OCALUI_SOURCE_ROOT", "").strip()
    return Path(env_val).expanduser() if env_val else None


def build_cv_snapshot(
    ocalui_root: Path | None = None,
    fallback_wiki_root: Path | None = None,
) -> CvBaseSnapshot:
    hasher = hashlib.sha256()
    files_hashed: list[str] = []
    facts_count = 0

    resolved_root = resolve_ocalui_root(ocalui_root)
    claims_file = resolved_root / "docs" / "CLAIMS_LEDGER.md" if resolved_root else None
    data_dir = resolved_root / "src" / "data" if resolved_root else None

    if resolved_root and claims_file and data_dir and claims_file.exists() and data_dir.exists():
        source_mode = "ocalui_repo"
        targets = [claims_file] + sorted(
            p for p in data_dir.glob("*.ts") if p.is_file()
        )
        for path in targets:
            raw = path.read_bytes()
            rel = str(path.relative_to(resolved_root))
            hasher.update(rel.encode("utf-8") + b"\0" + raw + b"\0")
            files_hashed.append(rel)
            if path.name == "CLAIMS_LEDGER.md":
                text = raw.decode("utf-8", errors="replace")
                facts_count = len(re.findall(r"^\|\s*F\d+\s*\|", text, flags=re.MULTILINE))
    else:
        source_mode = "local_wiki_fallback"
        wiki_root = fallback_wiki_root or Path(__file__).resolve().parents[2] / "wiki"
        targets = sorted(p for p in wiki_root.rglob("*.md") if p.is_file())
        for path in targets:
            raw = path.read_bytes()
            rel = str(path.relative_to(wiki_root))
            hasher.update(rel.encode("utf-8") + b"\0" + raw + b"\0")
            files_hashed.append(rel)
            facts_count += len(re.findall(r"\[F\d+\]", raw.decode("utf-8", errors="replace")))

    return CvBaseSnapshot(
        sha256=hasher.hexdigest(),
        source_mode=source_mode,
        files_hashed=files_hashed,
        verified_facts_count=max(facts_count, 1),
        generated_at=datetime.now(timezone.utc).isoformat(),
    )
