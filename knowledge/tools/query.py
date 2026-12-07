#!/usr/bin/env python3
"""Lightweight cross-agent retrieval for the migrated PD-RW knowledge store.

Reuses EvoScientist's own lexical ranker (CJK bigrams + IDF) instead of
implementing a second search engine. Reads only the private store and prints
small, targeted results; agents never need to load the whole knowledge base.

Usage:
  python knowledge/tools/query.py --query "矩阵乘法 算法发现" --limit 5
  python knowledge/tools/query.py --query "operator learning" --scope public --json
  python knowledge/tools/query.py --id P-68fc09af21eb93 --related
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from EvoScientist.memory.search import search_documents
from EvoScientist.memory.types import (
    MemoryScope,
    MemoryType,
    ObservationSearchDocument,
    ObservationSearchMode,
)

KNOWLEDGE_DIR = Path(os.environ["PD_RW_KNOWLEDGE_DIR"]).resolve()
LEDGER = KNOWLEDGE_DIR / "ledger"


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def load() -> tuple[list[dict], list[dict], list[dict], list[dict], dict[str, str]]:
    entries = read_jsonl(LEDGER / "knowledge_entries.jsonl")
    edges = read_jsonl(LEDGER / "knowledge_edges.jsonl")
    lessons = read_jsonl(LEDGER / "lessons.jsonl")
    modules = read_jsonl(LEDGER / "reusable_modules.jsonl")
    id_map = read_jsonl(LEDGER / "id_map.jsonl")
    privacy = {r["asset_id"]: r["privacy"] for r in id_map}
    privacy.update({r["legacy_id"]: r["privacy"] for r in id_map})
    return entries, edges, lessons, modules, privacy


def make_documents(entries: list[dict], lessons: list[dict], modules: list[dict]) -> list[ObservationSearchDocument]:
    docs: list[ObservationSearchDocument] = []
    for row in entries:
        mig = row.get("migration") or {}
        summary = str(row.get("title") or row.get("id"))
        body = "\n".join(
            [
                str(row.get("claim") or ""),
                json.dumps(row.get("content") or {}, ensure_ascii=False),
                json.dumps(row.get("conditions") or {}, ensure_ascii=False),
            ]
        )
        docs.append(
            ObservationSearchDocument(
                observation_id=mig.get("asset_id") or row["id"],
                path=str(LEDGER / "knowledge_entries.jsonl"),
                memory_type=MemoryType.SEMANTIC,
                scope=MemoryScope.GLOBAL,
                summary=summary,
                body=body,
                text=summary + "\n" + body,
                created_at=row.get("updated_at"),
                source_session_id=row.get("id"),
            )
        )
    for row in lessons:
        summary = str(row.get("title") or row.get("id"))
        body = json.dumps(row, ensure_ascii=False)
        oid = "LESSON-" + hashlib.sha256(str(row.get("id", "")).encode()).hexdigest()[:10].upper()
        docs.append(
            ObservationSearchDocument(
                observation_id=oid,
                path=str(LEDGER / "lessons.jsonl"),
                memory_type=MemoryType.PROCEDURAL,
                scope=MemoryScope.GLOBAL,
                summary=summary,
                body=body,
                text=summary + "\n" + body,
            )
        )
    for row in modules:
        summary = str(row.get("name") or row.get("module_id"))
        body = json.dumps(row, ensure_ascii=False)
        oid = "MOD-" + hashlib.sha256(str(row.get("module_id", "")).encode()).hexdigest()[:10].upper()
        docs.append(
            ObservationSearchDocument(
                observation_id=oid,
                path=str(LEDGER / "reusable_modules.jsonl"),
                memory_type=MemoryType.SEMANTIC,
                scope=MemoryScope.GLOBAL,
                summary=summary,
                body=body,
                text=summary + "\n" + body,
            )
        )
    return docs


def brief(row: dict, hit: dict, entries: list[dict]) -> dict[str, Any]:
    by_asset = {(r.get("migration") or {}).get("asset_id"): r for r in entries}
    src = by_asset.get(hit["observation_id"], {})
    sb = src.get("source_binding") or {}
    return {
        "asset_id": hit["observation_id"],
        "legacy_id": src.get("id"),
        "kind": src.get("kind"),
        "title": hit["summary"],
        "status": src.get("status"),
        "evidence_grade": src.get("evidence_grade"),
        "source_url": sb.get("source_url"),
        "score": round(float(hit.get("score") or 0), 3),
        "matches": hit.get("matches", [])[:2],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Retrieve migrated PD-RW knowledge by topic or ID.")
    parser.add_argument("--query", help="search query (supports CJK and ASCII terms)")
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--scope", choices=["all", "public"], default="all")
    parser.add_argument("--kind", help="filter by legacy kind, e.g. algorithm_mechanism")
    parser.add_argument("--id", help="show one record by legacy or asset ID")
    parser.add_argument("--related", action="store_true", help="with --id, show typed edges")
    parser.add_argument("--json", action="store_true", help="machine-readable output")
    args = parser.parse_args()

    entries, edges, lessons, modules, privacy = load()
    docs = make_documents(entries, lessons, modules)

    if args.id:
        record = next(
            (r for r in entries if r["id"] == args.id or (r.get("migration") or {}).get("asset_id") == args.id),
            None,
        )
        if record is None:
            print(json.dumps({"error": "not found", "id": args.id}, ensure_ascii=False))
            return
        aid = (record.get("migration") or {}).get("asset_id")
        out: dict[str, Any] = {"record": record}
        if args.related:
            out["edges"] = [
                e for e in edges if e["from"] == aid or e["to"] == aid
            ]
        print(json.dumps(out, ensure_ascii=False, indent=2 if args.json else None))
        return

    if not args.query:
        parser.error("--query or --id is required")

    if args.scope == "public":
        docs = [d for d in docs if privacy.get(d.observation_id) == "public_safe"]
    if args.kind:
        allowed = {(r.get("migration") or {}).get("asset_id") for r in entries if r.get("kind") == args.kind}
        docs = [d for d in docs if d.observation_id in allowed or d.path.endswith("lessons.jsonl") and False]

    hits = search_documents(documents=docs, query=args.query, limit=args.limit, mode=ObservationSearchMode.RANKED)
    results = [brief(row, hit, entries) for row, hit in ((None, h) for h in hits)]
    if args.json:
        print(json.dumps({"query": args.query, "count": len(results), "results": results}, ensure_ascii=False, indent=2))
    else:
        for i, r in enumerate(results, 1):
            print(f"{i}. [{r['asset_id']}] {r['title']}  ({r['kind']}/{r['status']}, grade={r['evidence_grade']}, score={r['score']})")
            print(f"   legacy={r['legacy_id']}  source={r['source_url']}")
            for m in r["matches"]:
                print(f"   - {m[:180]}")


if __name__ == "__main__":
    main()
