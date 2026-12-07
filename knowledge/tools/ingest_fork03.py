#!/usr/bin/env python3
"""Promote a selected FORK-03 finding subset into EvoScientist's native memory.

Reads only the private FORK-03 ledger and writes only to EvoScientist's native
observation store. Idempotent: existing source_session_id mappings are skipped;
the upstream store also deduplicates by content.

Usage:
  PD_RW_KNOWLEDGE_DIR=<private-store> EVOSCIENTIST_DATA_DIR=<evo-data> \
    python knowledge/tools/ingest_fork03.py [--dry-run]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from EvoScientist.memory.observations.store import record_observation_file
from EvoScientist.memory.types import MemoryScope, MemorySourceType, MemoryType

KNOWLEDGE_DIR = Path(os.environ["PD_RW_KNOWLEDGE_DIR"]).resolve()
DATA_DIR = Path(os.environ["EVOSCIENTIST_DATA_DIR"]).resolve()
FORK_DIR = KNOWLEDGE_DIR / "fork03"
ENTRIES = FORK_DIR / "ledger" / "entries.jsonl"
NATIVE_MAP = FORK_DIR / "ledger" / "native_map.jsonl"
MEMORY_DIR = DATA_DIR / "memories"

# Only these kinds are promoted; every hypothesis is included explicitly below.
PROMOTE_KINDS = {
    "algorithm_mechanism", "basic_theory", "mechanism", "reusable_framework",
    "architecture", "research_principle", "failure_mechanism", "correction",
    "discovery_record", "unimplemented_claim", "next_generation_concept",
}

MEMORY_TYPES = {
    "research_principle": MemoryType.PROCEDURAL,
    "discovery_record": MemoryType.EPISODIC,
    "failure_mechanism": MemoryType.EPISODIC,
}


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl_if_changed(path: Path, rows: list[dict[str, Any]]) -> bool:
    rendered = "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n" for r in rows)
    if path.exists() and path.read_text(encoding="utf-8") == rendered:
        return False
    path.write_text(rendered, encoding="utf-8")
    return True


def build_observation(row: dict[str, Any]) -> tuple[str, str, MemoryType]:
    eid = row["id"]
    sb = row.get("source_binding") or {}
    cond = row.get("conditions") or {}
    content = row.get("content") or {}
    parts = [
        f"[{eid}] {row['title']}",
        f"陈述：{row.get('claim', '')}",
        f"机制：{content.get('mechanism', '')}",
        f"证据：{json.dumps(row.get('evidence') or {}, ensure_ascii=False)}",
        f"来源：{sb.get('source_url') or sb.get('locator') or '原创综合'}（{sb.get('locator', '')}）",
    ]
    effective = cond.get("effective_conditions") or []
    limits = cond.get("limitations") or ""
    if effective:
        parts.append("适用条件：" + "；".join(str(x) for x in effective))
    if limits:
        parts.append("边界：" + str(limits))
    observation = "\n".join(p for p in parts if p)
    why = (
        f"跨 Agent 复用条目 {eid}（{row.get('kind')}/{row.get('status')}，"
        f"证据等级 {row.get('evidence_grade')}）。"
        "用于算法发现机制审计、创新假设立项与新旧知识关联；"
        "未验证内容不得作为既定结论引用。"
    )
    mtype = MEMORY_TYPES.get(row.get("kind"), MemoryType.SEMANTIC)
    return observation, why, mtype


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    rows = [r for r in read_jsonl(ENTRIES) if r.get("kind") in PROMOTE_KINDS]
    existing = read_jsonl(NATIVE_MAP) if NATIVE_MAP.exists() else []
    by_id = {r["id"]: r for r in existing}
    created = reused = skipped = 0
    changed = False
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    for row in rows:
        eid = row["id"]
        if eid in by_id:
            skipped += 1
            continue
        observation, why, mtype = build_observation(row)
        if args.dry_run:
            created += 1
            continue
        result = record_observation_file(
            memory_dir=MEMORY_DIR,
            project_id="FORK-03",
            memory_type=mtype,
            summary=f"[{eid}] {row['title']}",
            observation=observation,
            why_it_matters=why,
            scope=MemoryScope.GLOBAL,
            source_type=MemorySourceType.TURN,
            source_session_id=f"FORK-03:{eid}",
            source_agent="fork03-ingest",
            evidence=json.dumps({
                "grade": row.get("evidence_grade"),
                "status": row.get("status"),
                "url": (row.get("source_binding") or {}).get("source_url"),
                "locator": (row.get("source_binding") or {}).get("locator"),
            }, ensure_ascii=False),
        )
        oid = result.get("observation_id")
        path = result.get("path")
        if not result.get("created"):
            # Dedup by upstream: reuse the existing ID returned by the store.
            if not oid:
                skipped += 1
                continue
            reused += 1
        else:
            created += 1
        by_id[eid] = {
            "id": eid,
            "native_observation_id": oid,
            "path": str(path) if path else None,
            "memory_type": mtype.value if hasattr(mtype, "value") else str(mtype),
            "ingested_at": now,
        }
        changed = True

    if changed and not args.dry_run:
        write_jsonl_if_changed(NATIVE_MAP, [by_id[k] for k in sorted(by_id)])
    print(json.dumps({
        "dry_run": args.dry_run,
        "candidates": len(rows),
        "created": created,
        "reused_or_deduped": reused,
        "skipped_existing": skipped,
        "map_entries": len(by_id),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
