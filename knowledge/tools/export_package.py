#!/usr/bin/env python3
"""Task-scoped knowledge package export for web-only hosts (FORK-05).

ChatGPT / Gemini Web cannot read local files.  This tool produces a small,
paste-ready Markdown bundle containing ONLY what is relevant to the current
task: theory, algorithm mechanisms, reference code blueprints, verified
experience and evidence pointers.  It never exports the full private library.

Safety
------
* default scope is ``public``; ``--scope all`` is allowed only for a private,
  in-session read and the output is marked DO-NOT-SHARE.
* only a whitelist of fields is emitted.  Local absolute paths, ``extra.raw``,
  ``CASE-*`` records, private locators and raw evidence files are NEVER copied.
* CANDIDATE / HYPOTHESIS / UNVERIFIED stay labelled as such; nothing is upgraded.
* reference_code is a blueprint, not executable or verified code.

Usage:
  python knowledge/tools/export_package.py --query "preconditioner condition number" \
      --limit 5 --out ./packet.md
  python knowledge/tools/export_package.py --id F4-E01 --related --out ./packet.md
  python knowledge/tools/export_package.py --query "评估器 共演化" --scope all --out ./private.md
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

# reuse.py intentionally requires PD_RW_KNOWLEDGE_DIR at import time.  For
# --help only, supply a throwaway placeholder so argparse can print usage
# without touching any private path; real calls must use the private launcher.
_HELP = any(a in ("-h", "--help") for a in sys.argv[1:])
if _HELP and "PD_RW_KNOWLEDGE_DIR" not in os.environ:
    os.environ["PD_RW_KNOWLEDGE_DIR"] = str(HERE)
elif not _HELP and "PD_RW_KNOWLEDGE_DIR" not in os.environ:
    sys.exit(
        "PD_RW_KNOWLEDGE_DIR is not set. Call the private-side launcher:\n"
        "  bash <private-KB>/tools/export.sh --query '...' --out packet.md\n"
        "(Direct calls require PD_RW_KNOWLEDGE_DIR plus an interpreter with EvoScientist deps.)"
    )

import reuse  # noqa: E402  (same directory; loads EvoScientist search + private KB)

STATUS_NOTE = (
    "> 状态语义：`PUBLISHED`=公开来源事实；`CANDIDATE`=候选；"
    "`HYPOTHESIS/UNVERIFIED`=未验证假设；`ATTESTED`=有固定评估器与原始日志的真实结果。"
    "候选/假设不是结论。`reference_code` 只是蓝本，非可执行、非已验证。"
)


def _safe_full(row: dict) -> dict[str, Any]:
    """Whitelist-only projection of a record — no local paths / extra / raw."""
    content = row.get("content") or {}
    cond = row.get("conditions") or {}
    sb = row.get("source_binding") or {}
    out: dict[str, Any] = {
        "id": row.get("id"),
        "layer": row.get("_layer"),
        "asset_class": reuse.classify(row),
        "kind": row.get("kind"),
        "title": row.get("title"),
        "status": row.get("status"),
        "evidence_grade": row.get("evidence_grade"),
        "source_url": sb.get("source_url"),  # public citation URL only
    }
    for key in ("claim", "mechanism", "effectiveness", "limitations"):
        val = content.get(key) or row.get(key)
        if val:
            out[key] = val
    eff = cond.get("effective_conditions")
    if eff:
        out["effective_conditions"] = eff
    tags = row.get("tags")
    if tags:
        out["tags"] = tags
    return out


def _fmt_value(v: Any) -> str:
    if isinstance(v, (list, tuple)):
        return "；".join(str(x) for x in v)
    if isinstance(v, dict):
        return "；".join(f"{k}={x}" for k, x in v.items())
    return str(v)


def _render_record(row: dict, idx: int, hit: dict | None) -> list[str]:
    p = _safe_full(row)
    lines = [f"### {idx}. {p['title']}  [{p['id']}]", ""]
    meta = [f"类别: {p['asset_class']}", f"状态: {p['status']}"]
    if p.get("evidence_grade"):
        meta.append(f"证据等级: {p['evidence_grade']}")
    if p.get("source_url"):
        meta.append(f"来源: {p['source_url']}")
    if hit:
        meta.append(f"相关度: {round(float(hit.get('score') or 0), 3)}")
    lines.append("｜".join(meta))
    lines.append("")
    for key in ("claim", "mechanism", "effectiveness", "limitations", "effective_conditions", "tags"):
        if p.get(key):
            lines.append(f"- **{key}**: {_fmt_value(p[key])}")
    return lines


def _render_related(rid: str, bundle: dict) -> list[str]:
    lines: list[str] = []
    edges = bundle.get("edges") or []
    evidence = bundle.get("evidence") or []
    if edges:
        lines.append(f"- 关系边 ({len(edges)}): " + "；".join(
            f"{e.get('from')} -[{e.get('relation')}]-> {e.get('to')}" for e in edges[:6]
        ))
    if evidence:
        lines.append(f"- 证据指针 ({len(evidence)}，正文不外发): " + "；".join(
            str(e.get("source_url") or e.get("locator") or e.get("id")) for e in evidence[:4]
        ))
    evo = bundle.get("state_evolution") or []
    if evo:
        lines.append(f"- 状态演化 ({len(evo)}): " + "；".join(
            f"{m.get('from_status')}->{m.get('to_status')}" for m in evo[:4]
        ))
    return lines


def build_package(*, query: str | None, rid: str | None, related: bool,
                  scope: str, limit: int, max_chars: int) -> str:
    entries, edges, evidence = reuse.load_all()
    docs, by_id = reuse.make_docs(entries, scope)
    lines: list[str] = [
        "# 知识包（任务按需导出）",
        "",
        f"- 导出时间：任务会话内生成（FORK-05）",
        f"- 检索范围：`{scope}`",
        f"- 查询：`{query or '(按 ID 取回)'}`" + (f"；记录 ID：`{rid}`" if rid else ""),
        f"- 记录总数（全库，供参考）：{len(entries)}；本包仅含命中小包，非全库。",
        "",
        STATUS_NOTE,
        "",
    ]
    if scope != "public":
        lines += ["> ⚠ 私有范围导出：仅限本会话使用，禁止贴到公开渠道。", ""]

    if rid:
        row = by_id.get(rid)
        if row is None:
            lines += ["未找到该 ID 或超出当前范围。", ""]
        else:
            lines += _render_record(row, 1, None)
            lines.append("")
            if related:
                b = reuse.related_bundle(rid, by_id, edges, evidence)
                lines += _render_related(rid, b)
                lines.append("")
    else:
        hits = reuse.search_documents(documents=docs, query=query or "", limit=limit,
                                      mode=reuse.ObservationSearchMode.RANKED)
        if not hits:
            lines += ["未命中公开安全记录；可调整查询词或改用 `--scope all`（仅会话内）。", ""]
        for i, h in enumerate(hits, 1):
            row = by_id[h["observation_id"]]
            lines += _render_record(row, i, h)
            if related:
                lines += _render_related(row["id"], reuse.related_bundle(row["id"], by_id, edges, evidence))
            lines.append("")

    lines += [
        "---",
        "使用约定：仅作为推理输入与假设来源；引用数值须带适用条件；"
        "不得把候选/假设表述为已证实结论；不要二次分发完整私有库。",
    ]
    text = "\n".join(lines)
    if len(text) > max_chars:
        text = text[:max_chars] + f"\n\n…（已达到 {max_chars} 字符上限，包被截断）"
    return text


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--query")
    ap.add_argument("--id")
    ap.add_argument("--related", action="store_true")
    ap.add_argument("--limit", type=int, default=5)
    ap.add_argument("--scope", choices=["public", "all"], default="public")
    ap.add_argument("--max-chars", type=int, default=12000)
    ap.add_argument("--out", help="output .md path; omit to print to stdout")
    args = ap.parse_args()
    if not args.query and not args.id:
        ap.error("--query or --id is required")

    text = build_package(query=args.query, rid=args.id, related=args.related,
                         scope=args.scope, limit=args.limit, max_chars=args.max_chars)
    if args.out:
        out = Path(args.out).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print(f"wrote {out} ({len(text)} chars, scope={args.scope})")
    else:
        print(text)


if __name__ == "__main__":
    main()
