#!/usr/bin/env python3
"""Unified, budget-limited cross-agent knowledge entry point (FORK-04).

One CLI over all six private ledgers (v0.6 / FORK-03 / FORK-04 / SCIENCE-LEARN-01/02/03).  It returns a
small "bundle" with classification, provenance, evidence and typed relations, so
a calling agent never has to read the whole knowledge base.

Safety
------
* default scope is ``public``; private content requires ``--scope all``;
* nothing here claims a host is compatible: ``--manifest`` reports which hosts
  were actually exercised.  Untested hosts are labelled UNTESTED.
* "executable_code" is only assigned when a record explicitly says it is
  executable; all code blueprints are reported as "reference_code".

Usage:
  python knowledge/tools/reuse.py --manifest
  python knowledge/tools/reuse.py --query "preconditioner representation" --limit 3
  python knowledge/tools/reuse.py --query "谱 区间 迁移" --scope all --json
  python knowledge/tools/reuse.py --id F4-E01 --related --json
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

from EvoScientist.memory.search import search_documents  # noqa: E402
from EvoScientist.memory.types import (  # noqa: E402
    MemoryScope,
    MemoryType,
    ObservationSearchDocument,
    ObservationSearchMode,
)

KNOWLEDGE_DIR = Path(os.environ["PD_RW_KNOWLEDGE_DIR"]).resolve()

# Statuses are evidence-based (FORK-05, 2026-12-07). Never upgrade to TESTED
# without a real skill-discovery + retrieval call from that host itself.
HOST_STATUS = {
    "workbuddy": {
        "status": "TESTED",
        "evidence": (
            "FORK-02/03/04 local retrieval used to design E1; FORK-05 real end-to-end: "
            "shared launcher --manifest + --id F4-E01 --related + research use in this host"
        ),
        "limitation": "only the local WorkBuddy process in this environment",
    },
    "evoscientist": {
        "status": "PARTIAL",
        "evidence": "native observation files written and read via upstream store/search APIs; CLI --version/--help run",
        "limitation": "no LLM backend configured, so no real agent turn was executed",
    },
    "codex": {
        "status": "PARTIAL",
        "evidence": (
            "FORK-05: codex exec v0.162.1 real model call; skill discovered at "
            "~/.codex/skills/cross-agent-knowledge-reuse/SKILL.md; shared command attempted by the model"
        ),
        "limitation": (
            "command runner failed with ShellExecuteExW setup-helper error 1223 in this sandbox; "
            "no retrieval result returned from inside Codex (stdin-closed single call)"
        ),
    },
    "antigravity": {
        "status": "TESTED",
        "evidence": (
            "FORK-05: agy 1.5.20 real print-mode call discovered/read the skill and ran the shared "
            "launcher; caller reported records=556 (rtk supplied on PATH for this one call)"
        ),
        "limitation": "needs rtk on PATH for the host's PreToolUse hook; status is for this machine only",
    },
    "gemini-cli": {
        "status": "NOT_INSTALLED",
        "evidence": "no `gemini` executable on PATH, no gemini.exe found under user/AppData or workbuddy binaries",
        "limitation": "~.gemini/config/skills exists but belongs to Antigravity, not a standalone Gemini CLI",
    },
    "chatgpt": {
        "status": "EXPORT_ONLY",
        "evidence": "ChatGPT web cannot access local files; FORK-05 adds export_package.py for task-scoped bundles",
        "limitation": "no account/API call used; web host must paste an exported bundle manually",
    },
}


def _read(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def load_all() -> tuple[list[dict], dict[str, list[dict]], dict[str, list[dict]]]:
    entries: list[dict] = []
    edges: dict[str, list[dict]] = {}
    evidence: dict[str, list[dict]] = {}

    v06 = _read(KNOWLEDGE_DIR / "ledger" / "knowledge_entries.jsonl")
    for row in v06:
        row = dict(row)
        row["id"] = row.get("asset_id") or row.get("id")
        row["_layer"] = "v0.6"
        row["_public"] = bool(row.get("public_safe")) and row.get("kind") != "case"
        entries.append(row)
    edges["v0.6"] = _read(KNOWLEDGE_DIR / "ledger" / "knowledge_edges.jsonl")
    evidence["v0.6"] = []

    for layer in ("fork03", "fork04", "science-learn-01", "science-learn-02", "science-learn-03"):
        base = KNOWLEDGE_DIR / layer / "ledger"
        rows = _read(base / "entries.jsonl")
        for row in rows:
            row = dict(row)
            row["_layer"] = layer
            row["_public"] = row.get("privacy") == "public_safe"
            entries.append(row)
        edges[layer] = _read(base / "relations.jsonl")
        evidence[layer] = _read(base / "evidence.jsonl")
    return entries, edges, evidence


def classify(row: dict) -> str:
    status = str(row.get("status", "")).upper()
    kind = str(row.get("kind", "")).lower()
    if status in {"HYPOTHESIS", "UNVERIFIED"} or "hypoth" in kind:
        return "innovation_hypothesis"
    if status == "ATTESTED" or kind in {"verified_experiment", "failure_record", "applicability_boundary"}:
        return "verified_experience"
    if row.get("executable") is True:
        return "executable_code"
    if "code" in kind and row.get("executable_verified") is True:
        return "executable_code"
    if "code" in kind or "module" in kind:
        return "reference_code"
    return "reference_knowledge"


def _body(row: dict) -> str:
    content = row.get("content") or {}
    cond = row.get("conditions") or {}
    parts = [
        row.get("claim", ""),
        content.get("mechanism", ""),
        content.get("effectiveness", ""),
        content.get("limitations", ""),
        " ".join(str(x) for x in (cond.get("effective_conditions") or [])),
        " ".join(str(x) for x in (row.get("tags") or [])),
        (row.get("source_binding") or {}).get("source_url", ""),
    ]
    return "\n".join(str(p) for p in parts if p)


def make_docs(entries: list[dict], scope: str) -> tuple[list[ObservationSearchDocument], dict[str, dict]]:
    by_id = {}
    docs = []
    for row in entries:
        eid = row.get("id")
        if not eid or eid in by_id:
            continue
        if scope == "public" and not row.get("_public"):
            continue
        by_id[eid] = row
        summary = f"[{eid}] {row.get('title', '')}"
        body = _body(row)
        docs.append(ObservationSearchDocument(
            observation_id=eid,
            path=str(KNOWLEDGE_DIR),
            memory_type=MemoryType.SEMANTIC,
            scope=MemoryScope.GLOBAL,
            summary=summary,
            body=body,
            text=summary + "\n" + body,
        ))
    return docs, by_id


def brief(row: dict, hit: dict | None = None) -> dict[str, Any]:
    sb = row.get("source_binding") or {}
    return {
        "id": row.get("id"),
        "layer": row.get("_layer"),
        "asset_class": classify(row),
        "kind": row.get("kind"),
        "title": row.get("title"),
        "status": row.get("status"),
        "evidence_grade": row.get("evidence_grade"),
        "source_url": sb.get("source_url"),
        "locator": sb.get("locator"),
        "score": round(float((hit or {}).get("score") or 0), 3),
        "matches": [(hit or {}).get("matches", [])][0][:2] if hit else [],
    }


def related_bundle(eid: str, rows: dict[str, dict], edges: dict, evidence: dict) -> dict[str, Any]:
    row = rows.get(eid)
    layer = row.get("_layer") if row else None
    out: dict[str, Any] = {
        "edges": [e for e in edges.get(layer, []) if e.get("from") == eid or e.get("to") == eid],
        "evidence": [e for e in evidence.get(layer, []) if e.get("entry_id") == eid],
    }
    if layer == "fork03":
        hyp = _read(KNOWLEDGE_DIR / "fork03" / "ledger" / "hypotheses.jsonl")
        native = _read(KNOWLEDGE_DIR / "fork03" / "ledger" / "native_map.jsonl")
        out["hypotheses"] = [h for h in hyp if h.get("source_entry") == eid]
        out["native"] = [m for m in native if m.get("id") == eid]
    if layer == "fork04":
        evo = _read(KNOWLEDGE_DIR / "fork04" / "ledger" / "state_evolution.jsonl")
        native = _read(KNOWLEDGE_DIR / "fork04" / "ledger" / "native_map.jsonl")
        out["state_evolution"] = [m for m in evo if m.get("entry_id") == eid]
        out["native"] = [m for m in native if m.get("id") == eid]
    if layer == "science-learn-01":
        hyp = _read(KNOWLEDGE_DIR / "science-learn-01" / "ledger" / "hypotheses.jsonl")
        native = _read(KNOWLEDGE_DIR / "science-learn-01" / "ledger" / "native_map.jsonl")
        out["hypotheses"] = [h for h in hyp if h.get("source_entry") == eid]
        out["native"] = [m for m in native if m.get("id") == eid]
    if layer == "science-learn-02":
        hyp = _read(KNOWLEDGE_DIR / "science-learn-02" / "ledger" / "hypotheses.jsonl")
        native = _read(KNOWLEDGE_DIR / "science-learn-02" / "ledger" / "native_map.jsonl")
        inventory = _read(KNOWLEDGE_DIR / "science-learn-02" / "ledger" / "code_inventory.jsonl")
        out["hypotheses"] = [h for h in hyp if h.get("source_entry") == eid]
        out["native"] = [m for m in native if m.get("id") == eid]
        out["code"] = [c for c in inventory
                       if c.get("url") == (row.get("source_binding") or {}).get("code_url")]
    if layer == "science-learn-03":
        hyp = _read(KNOWLEDGE_DIR / "science-learn-03" / "ledger" / "hypotheses.jsonl")
        native = _read(KNOWLEDGE_DIR / "science-learn-03" / "ledger" / "native_map.jsonl")
        inventory = _read(KNOWLEDGE_DIR / "science-learn-03" / "ledger" / "code_inventory.jsonl")
        mods = _read(KNOWLEDGE_DIR / "science-learn-03" / "ledger" / "code_modules.jsonl")
        verif = _read(KNOWLEDGE_DIR / "science-learn-03" / "ledger" / "verification.jsonl")
        out["hypotheses"] = [h for h in hyp if h.get("source_entry") == eid]
        out["native"] = [m for m in native if m.get("id") == eid]
        out["code"] = [c for c in inventory
                       if c.get("url") == (row.get("source_binding") or {}).get("code_url")]
        out["modules"] = [m for m in mods if m.get("source_entry") == eid]
        mids = {m["module_id"] for m in out["modules"]}
        out["verification"] = [v for v in verif if v.get("module_id") in mids]
    return out


def manifest(entries: list[dict]) -> dict[str, Any]:
    classes: dict[str, int] = {}
    layers: dict[str, int] = {}
    for row in entries:
        classes[classify(row)] = classes.get(classify(row), 0) + 1
        layers[row["_layer"]] = layers.get(row["_layer"], 0) + 1
    return {
        "bundle_version": "1.0",
        "records": len(entries),
        "by_layer": layers,
        "by_asset_class": classes,
        "hosts": HOST_STATUS,
        "rules": [
            "Use --scope public unless a private, in-session read is explicitly required.",
            "Executable code must be verified separately; reference_code is a blueprint only.",
            "HYPOTHESIS / UNVERIFIED / CANDIDATE are not results.",
            "Do not describe an UNTESTED host as compatible.",
        ],
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", action="store_true", help="show counts and tested-host status")
    ap.add_argument("--query", help="search query")
    ap.add_argument("--id", help="fetch one stable ID")
    ap.add_argument("--related", action="store_true", help="include typed edges, evidence and state history")
    ap.add_argument("--limit", type=int, default=5)
    ap.add_argument("--scope", choices=["public", "all"], default="public")
    ap.add_argument("--host", choices=sorted(HOST_STATUS), help="calling host; status is reported, never assumed")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    entries, edges, evidence = load_all()
    docs, by_id = make_docs(entries, args.scope)
    if args.manifest:
        out = manifest(entries)
        if args.host:
            out["caller"] = {"host": args.host, **HOST_STATUS[args.host]}
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return

    if not args.query and not args.id:
        ap.error("--query, --id or --manifest is required")

    if args.id:
        row = by_id.get(args.id)
        if row is None:
            print(json.dumps({"error": "not found or out of scope", "id": args.id}, ensure_ascii=False))
            return
        out: dict[str, Any] = {"record": brief(row), "full_record": row}
        if args.related:
            out.update(related_bundle(args.id, by_id, edges, evidence))
        if args.host:
            out["caller"] = {"host": args.host, **HOST_STATUS[args.host]}
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return

    hits = search_documents(documents=docs, query=args.query, limit=args.limit, mode=ObservationSearchMode.RANKED)
    results = [brief(by_id[h["observation_id"]], h) for h in hits]
    if args.related:
        for r in results:
            r["related"] = related_bundle(r["id"], by_id, edges, evidence)
    out = {
        "query": args.query,
        "scope": args.scope,
        "count": len(results),
        "results": results,
        "safety": "budget-limited bundle; do not treat CANDIDATE/HYPOTHESIS as verified results",
    }
    if args.host:
        out["caller"] = {"host": args.host, **HOST_STATUS[args.host]}
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
