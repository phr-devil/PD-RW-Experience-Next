#!/usr/bin/env python3
"""Lightweight cross-agent retrieval over the FORK-03 frontier-learning ledger.

Reuses EvoScientist's own lexical ranker (ASCII words + CJK bigrams + IDF).
Reads only the private FORK-03 store; prints small targeted results so other
agents never need to load the whole knowledge base.

Usage:
  python knowledge/tools/query_frontier.py --query "不变量 novelty 程序搜索" --limit 5
  python knowledge/tools/query_frontier.py --query "proxy evaluator" --status HYPOTHESIS --json
  python knowledge/tools/query_frontier.py --id F3-N01 --related
"""
from __future__ import annotations

import argparse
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
LEDGER = KNOWLEDGE_DIR / "fork03" / "ledger"

MEMORY_TYPES = {
    "research_principle": MemoryType.PROCEDURAL,
    "discovery_record": MemoryType.EPISODIC,
    "failure_mechanism": MemoryType.EPISODIC,
}


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def load() -> tuple[list[dict], list[dict], list[dict], list[dict]]:
    return (
        read_jsonl(LEDGER / "entries.jsonl"),
        read_jsonl(LEDGER / "relations.jsonl"),
        read_jsonl(LEDGER / "evidence.jsonl"),
        read_jsonl(LEDGER / "hypotheses.jsonl"),
    )


def make_documents(entries: list[dict]) -> list[ObservationSearchDocument]:
    docs = []
    for row in entries:
        eid = row["id"]
        content = row.get("content") or {}
        cond = row.get("conditions") or {}
        body = "\n".join(str(x) for x in [
            row.get("claim", ""),
            content.get("mechanism", ""),
            content.get("effectiveness", ""),
            content.get("limitations", ""),
            " ".join(str(x) for x in (cond.get("effective_conditions") or [])),
            " ".join(str(x) for x in (row.get("tags") or [])),
            (row.get("source_binding") or {}).get("source_url", ""),
        ] if x)
        summary = f"[{eid}] {row.get('title', '')}"
        docs.append(ObservationSearchDocument(
            observation_id=eid,
            path=str(LEDGER / "entries.jsonl"),
            memory_type=MEMORY_TYPES.get(row.get("kind"), MemoryType.SEMANTIC),
            scope=MemoryScope.GLOBAL,
            summary=summary,
            body=body,
            text=summary + "\n" + body,
        ))
    return docs


def brief(row: dict, hit: dict) -> dict[str, Any]:
    sb = row.get("source_binding") or {}
    return {
        "id": row["id"],
        "kind": row.get("kind"),
        "title": row.get("title"),
        "status": row.get("status"),
        "evidence_grade": row.get("evidence_grade"),
        "source_url": sb.get("source_url"),
        "locator": sb.get("locator"),
        "score": round(float(hit.get("score") or 0), 3),
        "matches": hit.get("matches", [])[:2],
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--query", help="search query (CJK and ASCII terms)")
    ap.add_argument("--limit", type=int, default=5)
    ap.add_argument("--scope", choices=["all", "public"], default="all")
    ap.add_argument("--kind", help="filter by kind, e.g. research_principle")
    ap.add_argument("--status", help="filter by status, e.g. HYPOTHESIS")
    ap.add_argument("--id", help="show one entry by stable ID")
    ap.add_argument("--related", action="store_true", help="with --id, show typed edges and evidence")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    args = ap.parse_args()

    entries, edges, evidence, hypotheses = load()
    by_id = {r["id"]: r for r in entries}

    if args.id:
        row = by_id.get(args.id)
        if row is None:
            print(json.dumps({"error": "not found", "id": args.id}, ensure_ascii=False))
            return
        out: dict[str, Any] = {"record": row}
        if args.related:
            out["edges"] = [e for e in edges if e["from"] == args.id or e["to"] == args.id]
            out["evidence"] = [e for e in evidence if e["entry_id"] == args.id]
            out["hypotheses"] = [h for h in hypotheses if h.get("source_entry") == args.id]
            out["native_map"] = read_jsonl(LEDGER / "native_map.jsonl") if (LEDGER / "native_map.jsonl").exists() else []
            out["native_map"] = [m for m in out["native_map"] if m["id"] == args.id]
        print(json.dumps(out, ensure_ascii=False, indent=2 if args.json else None))
        return

    if not args.query:
        ap.error("--query or --id is required")

    docs = make_documents(entries)
    if args.scope == "public":
        docs = [d for d in docs if (by_id[d.observation_id].get("privacy") == "public_safe")]
    if args.kind:
        docs = [d for d in docs if by_id[d.observation_id].get("kind") == args.kind]
    if args.status:
        docs = [d for d in docs if by_id[d.observation_id].get("status") == args.status]

    hits = search_documents(documents=docs, query=args.query, limit=args.limit, mode=ObservationSearchMode.RANKED)
    results = [brief(by_id[h["observation_id"]], h) for h in hits]
    if args.json:
        print(json.dumps({"query": args.query, "count": len(results), "results": results}, ensure_ascii=False, indent=2))
    else:
        for i, r in enumerate(results, 1):
            print(f"{i}. [{r['id']}] {r['title']}  ({r['kind']}/{r['status']}, grade={r['evidence_grade']}, score={r['score']})")
            print(f"   source={r['source_url'] or r['locator']}")
            for m in r["matches"]:
                print(f"   - {m[:180]}")


if __name__ == "__main__":
    main()
