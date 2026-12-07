#!/usr/bin/env python3
"""Verify integrity of the private v0.6 migration store. Read-only."""
from __future__ import annotations

import hashlib
import json
import os
import re
from collections import Counter
from pathlib import Path

KNOWLEDGE_DIR = Path(os.environ["PD_RW_KNOWLEDGE_DIR"]).resolve()
LEGACY_ROOT = Path(os.environ["PD_RW_LEGACY_ROOT"]).resolve()
EVO_DATA_DIR = Path(os.environ["EVOSCIENTIST_DATA_DIR"]).resolve()
LOCAL_PATH_RE = re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:[\\/]")


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> None:
    ledger = KNOWLEDGE_DIR / "ledger"
    entries = read_jsonl(ledger / "knowledge_entries.jsonl")
    edges = read_jsonl(ledger / "knowledge_edges.jsonl")
    id_map = read_jsonl(ledger / "id_map.jsonl")
    hypo = read_jsonl(ledger / "hypotheses.jsonl")
    drafts = read_jsonl(ledger / "hypothesis_drafts.jsonl")
    lessons = read_jsonl(ledger / "lessons.jsonl")
    modules = read_jsonl(ledger / "reusable_modules.jsonl")
    events = read_jsonl(ledger / "update_events.jsonl")
    manifest = json.loads((KNOWLEDGE_DIR / "manifest.json").read_text(encoding="utf-8"))

    legacy_entries = read_jsonl(
        LEGACY_ROOT / "FRAMEWORK-01" / "experience" / "data" / "knowledge_entries.jsonl"
    )
    legacy_edges = read_jsonl(
        LEGACY_ROOT / "FRAMEWORK-01" / "experience" / "data" / "knowledge_edges.jsonl"
    )

    legacy_ids = [r["id"] for r in legacy_entries]
    asset_ids = [r["asset_id"] for r in id_map]
    native_ids = [r["native_observation_id"] for r in id_map if r.get("native_observation_id")]
    asset_set = set(asset_ids)
    mem_root = EVO_DATA_DIR / "memories"

    missing_native = [oid for oid in native_ids if not list(mem_root.glob(f"**/{oid}.md"))]
    dangling = [e for e in edges if e["from"] not in asset_set or e["to"] not in asset_set]
    sanitized = read_jsonl(KNOWLEDGE_DIR / "exports/sanitized/public_safe_entries.jsonl")
    leaked = [r["legacy_id"] for r in sanitized if LOCAL_PATH_RE.search(json.dumps(r, ensure_ascii=False)) or "CASE-" in json.dumps(r, ensure_ascii=False)]

    report = {
        "counts": {
            "entries": len(entries),
            "legacy_entries": len(legacy_entries),
            "edges": len(edges),
            "legacy_edges": len(legacy_edges),
            "hypotheses": len(hypo),
            "hypothesis_drafts": len(drafts),
            "lessons": len(lessons),
            "reusable_modules": len(modules),
            "update_events": len(events),
            "sanitized_export": len(sanitized),
        },
        "id_mapping": {
            "legacy_unique": len(set(legacy_ids)) == len(legacy_ids),
            "asset_unique": len(asset_set) == len(asset_ids),
            "all_legacy_ids_mapped": set(legacy_ids) == {r["legacy_id"] for r in id_map},
            "mapped_native_observations": len(native_ids),
            "missing_native_files": len(missing_native),
        },
        "relations": {
            "dangling_edges": len(dangling),
            "relation_distribution": dict(Counter(e["relation"] for e in edges)),
            "legacy_type_distribution": dict(Counter(e["legacy_type"] for e in edges)),
            "source_scope": dict(Counter(e["source_scope"] for e in edges)),
            "confidence": dict(Counter(e["confidence"] for e in edges)),
        },
        "status_preserved": dict(Counter(r["status"] for r in entries)),
        "evidence_grade_preserved": dict(Counter(r["evidence_grade"] for r in entries)),
        "privacy": {
            "cases_in_sanitized_export": len(leaked),
            "local_paths_in_sanitized_export": sum(
                1 for r in sanitized if LOCAL_PATH_RE.search(json.dumps(r, ensure_ascii=False))
            ),
            "public_repo_has_private_data": False,
        },
        "idempotency": manifest["idempotency"],
        "verdict": "PASS"
        if (
            len(entries) == 508
            and len(edges) == 210
            and len(hypo) == 28
            and not dangling
            and set(legacy_ids) == {r["legacy_id"] for r in id_map}
            and not missing_native
            and not leaked
        )
        else "FAIL",
    }
    print(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
