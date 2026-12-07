#!/usr/bin/env python3
"""Idempotent migration of legacy PD-RW-Experience v0.6 assets.

Reads the frozen v0.6 ledger from a read-only source tree and writes a private
knowledge store outside the public fork. Optionally promotes a curated subset
into EvoScientist's native observation memory.

Required environment:
  PD_RW_LEGACY_ROOT      root of the frozen workbuddy-experience tree
  PD_RW_STAGING_ROOT     LEARN-04 FINAL_PACKAGE root
  PD_RW_KNOWLEDGE_DIR    destination private knowledge store (outside the repo)
  EVOSCIENTIST_DATA_DIR  EvoScientist data dir receiving native observations
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

LEGACY_ROOT = Path(os.environ["PD_RW_LEGACY_ROOT"]).resolve()
KNOWLEDGE_DIR = Path(os.environ["PD_RW_KNOWLEDGE_DIR"]).resolve()
STAGING_ROOT = Path(os.environ["PD_RW_STAGING_ROOT"]).resolve()
EVO_DATA_DIR = Path(os.environ["EVOSCIENTIST_DATA_DIR"]).resolve()

SRC_DATA = LEGACY_ROOT / "FRAMEWORK-01" / "experience" / "data"
SRC_EXP = LEGACY_ROOT / "FRAMEWORK-01" / "experience"
SRC_LEARN05 = LEGACY_ROOT / "LEARN-05"
SRC_LEARN03 = LEGACY_ROOT / "LEARN-03"
SRC_LEARN01 = LEGACY_ROOT / "LEARN-01"
SRC_LEARN02 = LEGACY_ROOT / "LEARN-02"
SRC_EVIDENCE = SRC_LEARN05 / "evidence"

LOCAL_PATH_RE = re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:[\\/]")
URL_RE = re.compile(r"https?://")
PRIVATE_RE = re.compile(r"private|未发表|内部资料", re.IGNORECASE)

PREFIX_BY_KIND = {
    "basic_theory": "THE",
    "algorithm_mechanism": "ALG",
    "algorithm_framework": "ALG",
    "research_method": "EXP",
    "hypothesis": "PRI",
    "case": "CASE",
}
RELATION_BY_TYPE = {
    "related_to": "related_to",
    "combines_with": "combines_with",
    "refines": "refines",
    "provides_tool_for": "provides_tool_for",
    "transfers_to": "transfers_to",
    "conflicts_with": "conflicts_with",
}


def now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def dump_jsonl(rows: list[dict[str, Any]]) -> str:
    return "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows)


def write_jsonl_if_changed(path: Path, rows: list[dict[str, Any]]) -> bool:
    content = dump_jsonl(rows)
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return True


def write_text_if_changed(path: Path, text: str) -> bool:
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return True


def copy_if_changed(src: Path, dst: Path) -> bool:
    if not src.is_file():
        return False
    if dst.exists() and sha256_file(src) == sha256_file(dst):
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    return True


def scrub(value: Any) -> Any:
    """Redact local absolute paths while preserving public URLs."""
    if isinstance(value, str):
        return LOCAL_PATH_RE.sub("[REDACTED_PATH]", value)
    if isinstance(value, list):
        return [scrub(v) for v in value]
    if isinstance(value, dict):
        return {k: scrub(v) for k, v in value.items() if k != "raw"}
    return value


def public_projection(row: dict[str, Any]) -> dict[str, Any]:
    sb = row.get("source_binding") or {}
    keep = {k: sb.get(k) for k in ("source_url", "source_titles", "source_type", "source_fidelity", "read_depth")}
    return scrub(
        {
            "title": row.get("title"),
            "claim": row.get("claim"),
            "content": row.get("content"),
            "conditions": row.get("conditions"),
            "evidence": row.get("evidence"),
            "source_binding": keep,
        }
    )


def source_url(row: dict[str, Any]) -> str:
    sb = row.get("source_binding") or {}
    url = sb.get("source_url") or ""
    if isinstance(url, list):
        url = next((u for u in url if isinstance(u, str) and URL_RE.search(u)), "")
    return str(url)


def is_public_safe(row: dict[str, Any]) -> bool:
    if row.get("kind") == "case":
        return False
    text = json.dumps(public_projection(row), ensure_ascii=False)
    return bool(URL_RE.search(text)) and not LOCAL_PATH_RE.search(text) and not PRIVATE_RE.search(text)


def asset_id(legacy_id: str, kind: str, used: set[str]) -> str:
    prefix = PREFIX_BY_KIND.get(kind, "EXP")
    suffix = sha256_bytes(legacy_id.encode("utf-8"))[:10].upper()
    candidate = f"{prefix}-{suffix}"
    n = 1
    while candidate in used:
        candidate = f"{prefix}-{suffix}-{n}"
        n += 1
    used.add(candidate)
    return candidate


def main() -> None:
    os.environ["EVOSCIENTIST_DATA_DIR"] = str(EVO_DATA_DIR)
    KNOWLEDGE_DIR.mkdir(parents=True, exist_ok=True)
    for sub in ("ledger", "assets/code", "assets/evidence", "assets/synthesis", "assets/raw_records", "exports/sanitized"):
        (KNOWLEDGE_DIR / sub).mkdir(parents=True, exist_ok=True)

    entries = read_jsonl(SRC_DATA / "knowledge_entries.jsonl")
    edges = read_jsonl(SRC_DATA / "knowledge_edges.jsonl")
    events = read_jsonl(SRC_DATA / "update_events.jsonl")
    hypo_drafts = read_jsonl(SRC_LEARN03 / "synthesis" / "INNOVATION_HYPOTHESES.jsonl") + read_jsonl(
        SRC_LEARN05 / "synthesis" / "INNOVATION_HYPOTHESES.jsonl"
    )
    lessons = read_jsonl(STAGING_ROOT / "lessons" / "MECHANISM_LESSONS_v06.jsonl")
    modules = read_jsonl(STAGING_ROOT / "algorithms" / "REUSABLE_MODULES.jsonl")
    import_ready = read_jsonl(STAGING_ROOT / "EXPERIENCE_IMPORT_READY.jsonl")

    old_map_path = KNOWLEDGE_DIR / "ledger" / "id_map.jsonl"
    old_map = {r["legacy_id"]: r for r in read_jsonl(old_map_path)} if old_map_path.exists() else {}

    used_ids: set[str] = set()
    id_map: list[dict[str, Any]] = []
    by_legacy: dict[str, dict[str, Any]] = {}
    for row in entries:
        legacy_id = row["id"]
        new_id = old_map.get(legacy_id, {}).get("asset_id") or asset_id(legacy_id, row.get("kind", ""), used_ids)
        used_ids.add(new_id)
        safe = is_public_safe(row)
        mapped = {
            "legacy_id": legacy_id,
            "asset_id": new_id,
            "kind": row.get("kind"),
            "status": row.get("status"),
            "evidence_grade": row.get("evidence_grade"),
            "privacy": "public_safe" if safe else "private",
            "native_observation_id": old_map.get(legacy_id, {}).get("native_observation_id"),
            "source_sha256": sha256_bytes(json.dumps(row, ensure_ascii=False, sort_keys=True).encode("utf-8")),
            "migrated_at": old_map.get(legacy_id, {}).get("migrated_at", now()),
        }
        id_map.append(mapped)
        by_legacy[legacy_id] = mapped

    migrated_rows: list[dict[str, Any]] = []
    for row in entries:
        m = by_legacy[row["id"]]
        migrated_rows.append(
            {
                **row,
                "migration": {
                    "asset_id": m["asset_id"],
                    "source_sha256": m["source_sha256"],
                    "privacy": m["privacy"],
                    "native_observation_id": m["native_observation_id"],
                    "migrated_at": m["migrated_at"],
                },
            }
        )

    migrated_edges: list[dict[str, Any]] = []
    dangling: list[str] = []
    for edge in edges:
        src, dst = edge.get("from"), edge.get("to")
        if src not in by_legacy or dst not in by_legacy:
            dangling.append(f"{src}->{dst}")
            continue
        a, b = by_legacy[src], by_legacy[dst]
        confidence = "hypothesis" if "HYPOTHESIS" in (a["status"], b["status"]) else "candidate"
        migrated_edges.append(
            {
                "from": a["asset_id"],
                "to": b["asset_id"],
                "relation": RELATION_BY_TYPE.get(edge.get("type", ""), "related_to"),
                "evidence": source_url(next((r for r in entries if r["id"] == src), {})) or f"legacy-edge:{src}->{dst}",
                "confidence": confidence,
                "source_scope": "public" if a["privacy"] == "public_safe" and b["privacy"] == "public_safe" else "private",
                "legacy_edge_id": f"{src}->{dst}",
                "legacy_type": edge.get("type"),
                "at": edge.get("at"),
            }
        )

    hypotheses = [
        {
            **row,
            "verification_status": "UNVERIFIED",
            "migration": {
                "asset_id": by_legacy[row["id"]]["asset_id"],
                "native_observation_id": by_legacy[row["id"]]["native_observation_id"],
                "authoritative_source": "FRAMEWORK-01/experience/data/knowledge_entries.jsonl",
            },
        }
        for row in entries
        if row.get("kind") == "hypothesis"
    ]
    draft_rows = [
        {**row, "migration": {"authoritative": False, "reason": "stage synthesis draft, subset of 28 authoritative hypotheses"}}
        for row in hypo_drafts
    ]
    lesson_rows = [
        {**row, "migration": {"asset_class": "research_experience", "source_file": "MECHANISM_LESSONS_v06.jsonl"}}
        for row in lessons
    ]
    module_rows = [
        {
            **row,
            "migration": {
                "asset_class": "reusable_code_metadata",
                "executable": False,
                "license_status": str(row.get("license") or "未标注"),
                "note": "metadata only; code never copied into public repo",
            },
        }
        for row in modules
    ]

    changed: list[str] = []
    def track(rel: str, was_changed: bool) -> None:
        if was_changed:
            changed.append(rel)

    track("ledger/knowledge_entries.jsonl", write_jsonl_if_changed(KNOWLEDGE_DIR / "ledger/knowledge_entries.jsonl", migrated_rows))
    track("ledger/knowledge_edges.jsonl", write_jsonl_if_changed(KNOWLEDGE_DIR / "ledger/knowledge_edges.jsonl", migrated_edges))
    track("ledger/update_events.jsonl", write_jsonl_if_changed(KNOWLEDGE_DIR / "ledger/update_events.jsonl", events))
    track("ledger/hypotheses.jsonl", write_jsonl_if_changed(KNOWLEDGE_DIR / "ledger/hypotheses.jsonl", hypotheses))
    track("ledger/hypothesis_drafts.jsonl", write_jsonl_if_changed(KNOWLEDGE_DIR / "ledger/hypothesis_drafts.jsonl", draft_rows))
    track("ledger/lessons.jsonl", write_jsonl_if_changed(KNOWLEDGE_DIR / "ledger/lessons.jsonl", lesson_rows))
    track("ledger/reusable_modules.jsonl", write_jsonl_if_changed(KNOWLEDGE_DIR / "ledger/reusable_modules.jsonl", module_rows))
    track("ledger/import_ready.jsonl", write_jsonl_if_changed(KNOWLEDGE_DIR / "ledger/import_ready.jsonl", import_ready))

    # Native observation promotion: public-safe entries + all hypotheses (explicitly unverified).
    from EvoScientist.memory.observations.store import record_observation_file
    from EvoScientist.memory.types import MemoryScope, MemorySourceType, MemoryType

    memory_dir = EVO_DATA_DIR / "memories"
    type_by_kind = {
        "basic_theory": MemoryType.SEMANTIC,
        "algorithm_framework": MemoryType.SEMANTIC,
        "algorithm_mechanism": MemoryType.SEMANTIC,
        "research_method": MemoryType.PROCEDURAL,
        "hypothesis": MemoryType.SEMANTIC,
        "case": MemoryType.EPISODIC,
    }
    created = skipped = refused = 0
    promoted = 0
    for row in entries:
        legacy_id = row["id"]
        m = by_legacy[legacy_id]
        eligible = m["privacy"] == "public_safe" or row.get("kind") == "hypothesis"
        if not eligible:
            continue
        promoted += 1
        if m["native_observation_id"]:
            skipped += 1
            continue
        marker = "[HYPOTHESIS, 未验证] " if row.get("kind") == "hypothesis" else "[CANDIDATE] "
        claim = str(row.get("claim") or row.get("title") or "").strip()
        conditions = json.dumps(row.get("conditions") or {}, ensure_ascii=False)
        body = marker + claim + "\n\n适用条件与限制：" + conditions[:1400]
        content = row.get("content") or {}
        why = str(content.get("core_mechanism") or content.get("innovation_opportunity") or row.get("title") or "")[:1600]
        if not why.strip():
            why = "记录该方法在后续研究决策中的可复用价值。"
        url = source_url(row)
        evidence = f"[{row.get('evidence_grade', '?')}] {url or 'legacy ledger (no public URL)'}"
        result = record_observation_file(
            memory_dir=memory_dir,
            project_id="P-PDRW-NEXT",
            memory_type=type_by_kind.get(row.get("kind", ""), MemoryType.SEMANTIC),
            summary=str(row.get("title") or legacy_id)[:240],
            observation=body,
            why_it_matters=why,
            scope=MemoryScope.GLOBAL,
            source_type=MemorySourceType.TURN,
            source_session_id=f"migration-v06-{legacy_id}",
            source_agent="migration-v06",
            evidence=evidence,
        )
        if result.get("created"):
            created += 1
        elif result.get("note"):
            refused += 1
        else:
            skipped += 1
        m["native_observation_id"] = result.get("observation_id")

    track("ledger/id_map.jsonl", write_jsonl_if_changed(KNOWLEDGE_DIR / "ledger/id_map.jsonl", id_map))
    # Patch native IDs back into the ledger after observation promotion.
    final_rows = []
    for row in migrated_rows:
        row = dict(row)
        row["migration"]["native_observation_id"] = by_legacy[row["id"]]["native_observation_id"]
        final_rows.append(row)
    track("ledger/knowledge_entries.jsonl", write_jsonl_if_changed(KNOWLEDGE_DIR / "ledger/knowledge_entries.jsonl", final_rows))
    final_hypotheses = []
    for row in hypotheses:
        row = dict(row)
        migration = dict(row.get("migration") or {})
        migration["native_observation_id"] = by_legacy[row["id"]]["native_observation_id"]
        row["migration"] = migration
        final_hypotheses.append(row)
    track("ledger/hypotheses.jsonl", write_jsonl_if_changed(KNOWLEDGE_DIR / "ledger/hypotheses.jsonl", final_hypotheses))

    # Copy code, evidence, synthesis and raw-record assets (private store only).
    copied: list[str] = []
    for src in sorted(SRC_EXP.glob("*.py")):
        if copy_if_changed(src, KNOWLEDGE_DIR / "assets/code/experience" / src.name):
            copied.append(src.name)
    vendor_src = SRC_EXP / "vendor"
    if vendor_src.is_dir():
        for src in sorted(vendor_src.rglob("*")):
            if src.is_file():
                rel = src.relative_to(vendor_src)
                if copy_if_changed(src, KNOWLEDGE_DIR / "assets/code/vendor" / rel):
                    copied.append(f"vendor/{rel}")
    for license_name in ("LICENSE_AutoSci_MIT.txt", "LICENSE_Paper2Agent_MIT.txt"):
        src = LEGACY_ROOT / "FRAMEWORK-01" / "evidence" / license_name
        copy_if_changed(src, KNOWLEDGE_DIR / "assets/code" / license_name)

    evidence_files = [
        *sorted(SRC_EVIDENCE.glob("*.json")),
        SRC_EVIDENCE / "ARCHITECTURE_FROZEN_v06.sha256",
        STAGING_ROOT / "SOURCE_MAP.csv",
        STAGING_ROOT / "INTEGRITY.sha256",
        STAGING_ROOT / "FINAL_REPORT.md",
    ]
    for src in evidence_files:
        if src.is_file():
            copy_if_changed(src, KNOWLEDGE_DIR / "assets/evidence" / src.name)

    synthesis_files = [
        SRC_LEARN01 / "synthesis" / "ALGORITHM_INSIGHTS.json",
        SRC_LEARN01 / "synthesis" / "RESEARCH_INSIGHTS.json",
        SRC_LEARN01 / "synthesis" / "INNOVATION_OPPORTUNITIES.json",
        SRC_LEARN01 / "synthesis" / "FINAL_REPORT.md",
        SRC_LEARN02 / "synthesis" / "SYNTHESIS_REPORT.md",
        SRC_LEARN03 / "synthesis" / "SYNTHESIS_REPORT.md",
        SRC_LEARN05 / "synthesis" / "SYNTHESIS_REPORT.md",
        SRC_LEARN05 / "synthesis" / "FINAL_REPORT.md",
        STAGING_ROOT / "synthesis" / "SYNTHESIS_REPORT.md",
    ]
    for src in synthesis_files:
        if src.is_file():
            copy_if_changed(src, KNOWLEDGE_DIR / "assets/synthesis" / src.name)

    for folder in ("papers", "algorithms"):
        for src in sorted((SRC_LEARN05 / folder).glob("*.jsonl")):
            copy_if_changed(src, KNOWLEDGE_DIR / "assets/raw_records" / f"{folder}__{src.name}")

    # Raw audit cache is provenance-only: record path/hash, do not duplicate.
    raw_manifest = []
    cache = SRC_LEARN05 / "work" / "audit_cache"
    if cache.is_dir():
        for src in sorted(cache.rglob("*")):
            if src.is_file():
                raw_manifest.append(
                    {
                        "source_path": str(src),
                        "size": src.stat().st_size,
                        "sha256": sha256_file(src),
                        "policy": "provenance-only, not duplicated",
                    }
                )
    write_jsonl_if_changed(KNOWLEDGE_DIR / "assets/raw_manifest.jsonl", raw_manifest)

    # Sanitized export for controlled external sharing (still kept in the private store).
    safe_rows = []
    for row in migrated_rows:
        if row["migration"]["privacy"] != "public_safe":
            continue
        safe_rows.append(
            {
                "id": row["migration"]["asset_id"],
                "legacy_id": row["id"],
                "kind": row["kind"],
                "title": scrub(row.get("title")),
                "claim": scrub(row.get("claim")),
                "conditions": scrub(row.get("conditions")),
                "evidence_grade": row.get("evidence_grade"),
                "status": row.get("status"),
                "source_url": scrub(source_url(row)),
            }
        )
    write_jsonl_if_changed(KNOWLEDGE_DIR / "exports/sanitized/public_safe_entries.jsonl", safe_rows)
    write_jsonl_if_changed(
        KNOWLEDGE_DIR / "exports/sanitized/public_safe_edges.jsonl",
        [e for e in migrated_edges if e["source_scope"] == "public"],
    )

    # Manifest with an idempotency fingerprint over all generated files.
    files = sorted(p for p in KNOWLEDGE_DIR.rglob("*") if p.is_file() and p.name != "manifest.json")
    digest = hashlib.sha256()
    for p in files:
        digest.update(str(p.relative_to(KNOWLEDGE_DIR)).encode("utf-8"))
        digest.update(sha256_file(p).encode("ascii"))
    fingerprint = digest.hexdigest()
    old_manifest = {}
    manifest_path = KNOWLEDGE_DIR / "manifest.json"
    if manifest_path.exists():
        old_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest = {
        "version": "1.0",
        "source": {
            "legacy_root": str(LEGACY_ROOT),
            "staging_root": str(STAGING_ROOT),
            "source_file_hashes": {
                name: sha256_file(SRC_DATA / name)
                for name in ("knowledge_entries.jsonl", "knowledge_edges.jsonl", "update_events.jsonl")
            },
        },
        "counts": {
            "entries": len(entries),
            "edges": len(edges),
            "mapped_edges": len(migrated_edges),
            "dangling_edges": len(dangling),
            "hypotheses": len(hypotheses),
            "hypothesis_drafts": len(draft_rows),
            "lessons": len(lessons),
            "reusable_modules": len(modules),
            "update_events": len(events),
            "public_safe_entries": sum(1 for m in id_map if m["privacy"] == "public_safe"),
            "promoted_to_native": promoted,
            "native_created": created,
            "native_skipped": skipped,
            "native_refused": refused,
            "sanitized_exports": len(safe_rows),
            "copied_asset_files": len(copied),
            "raw_provenance_only": len(raw_manifest),
        },
        "privacy": {"public_repo": False, "sanitized_export": "exports/sanitized/", "raw_paths_redacted": True},
        "idempotency": {
            "fingerprint": fingerprint,
            "run_count": old_manifest.get("idempotency", {}).get("run_count", 0) + 1,
            "unchanged_on_last_run": fingerprint == old_manifest.get("idempotency", {}).get("fingerprint"),
            "files_changed_this_run": changed,
        },
        "migrated_at": old_manifest.get("migrated_at", now()),
        "last_run_at": now(),
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    print(json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
