#!/usr/bin/env python3
"""Read-only integrity checks for the FORK-03 frontier-learning ledger."""
from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

KNOWLEDGE_DIR = Path(os.environ["PD_RW_KNOWLEDGE_DIR"]).resolve()
# No machine-specific default: the research data dir is always supplied by env.
DATA_DIR = Path(os.environ["EVOSCIENTIST_DATA_DIR"]).resolve()
FORK_DIR = KNOWLEDGE_DIR / "fork03"
LEDGER = FORK_DIR / "ledger"
SCHEMA = REPO_ROOT / "knowledge/schema/cross-algorithm-relations.schema.json"

RELATIONS = {"related_to", "combines_with", "refines", "provides_tool_for", "transfers_to",
             "conflicts_with", "supports", "instantiated_by"}
CONFIDENCES = {"candidate", "hypothesis", "attested"}


def read_jsonl(path: Path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> None:
    entries = read_jsonl(LEDGER / "entries.jsonl")
    edges = read_jsonl(LEDGER / "relations.jsonl")
    evidence = read_jsonl(LEDGER / "evidence.jsonl")
    hypotheses = read_jsonl(LEDGER / "hypotheses.jsonl")
    native = read_jsonl(LEDGER / "native_map.jsonl")

    ids = [e["id"] for e in entries]
    idset = set(ids)
    problems = []
    if len(ids) != len(idset):
        problems.append("duplicate entry IDs")

    for e in entries:
        if e.get("status") == "ATTESTED":
            problems.append(f"unexpected ATTESTED entry: {e['id']}")
        if e.get("evidence_grade") not in {"A", "B", "C"}:
            problems.append(f"bad evidence grade: {e['id']}")
        if e.get("status") == "HYPOTHESIS" and e.get("evidence_grade") != "C":
            problems.append(f"hypothesis without C grade: {e['id']}")

    for r in edges:
        if r["from"] not in idset and not r["from"].startswith("ALG-"):
            problems.append(f"dangling edge source: {r['from']}")
        if r["to"] not in idset and not r["to"].startswith("ALG-"):
            problems.append(f"dangling edge target: {r['to']}")
        if r["relation"] not in RELATIONS:
            problems.append(f"bad relation: {r['relation']}")
        if r["confidence"] not in CONFIDENCES:
            problems.append(f"bad confidence: {r['confidence']}")

    ev_ids = {e["evidence_id"] for e in evidence}
    if len(ev_ids) != len(evidence):
        problems.append("duplicate evidence IDs")
    for e in evidence:
        if e["entry_id"] not in idset:
            problems.append(f"evidence points to missing entry: {e['entry_id']}")
    for h in hypotheses:
        if h.get("source_entry") not in idset:
            problems.append(f"hypothesis points to missing entry: {h.get('source_entry')}")
        if h.get("status") != "UNVERIFIED":
            problems.append(f"hypothesis not UNVERIFIED: {h['id']}")
        for key in ("precondition", "behavior_change", "expected_effect", "verifier"):
            if not h.get(key):
                problems.append(f"hypothesis missing {key}: {h['id']}")

    mapped = {m["id"] for m in native}
    if len(mapped) != len(native):
        problems.append("duplicate native map IDs")
    missing_files = []
    for m in native:
        p = m.get("path")
        resolved = Path(p.lstrip("/")) if p else None
        if resolved is None or not (DATA_DIR / resolved).exists():
            missing_files.append(m["id"])
    if missing_files:
        problems.append(f"native observation files missing: {missing_files[:5]}")

    schema_ok = "not checked"
    try:
        import jsonschema
        schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        for r in edges:
            jsonschema.validate(r, schema)
        schema_ok = "PASS"
    except ImportError:
        schema_ok = "skipped (jsonschema unavailable)"
    except Exception as exc:  # validation error
        problems.append(f"schema validation: {exc}")
        schema_ok = "FAIL"

    fingerprint = hashlib.sha256(
        "".join(json.dumps(r, ensure_ascii=False, sort_keys=True) for r in entries + edges + evidence + hypotheses).encode("utf-8")
    ).hexdigest()

    print(json.dumps({
        "verdict": "PASS" if not problems else "FAIL",
        "entries": len(entries),
        "edges": len(edges),
        "evidence": len(evidence),
        "hypotheses_unverified": len(hypotheses),
        "native_observations": len(native),
        "schema_validation": schema_ok,
        "fingerprint": fingerprint,
        "problems": problems[:20],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
