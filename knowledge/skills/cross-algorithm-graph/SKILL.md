---
name: cross-algorithm-graph
description: "Maintain typed, evidence-graded relations between mathematical theories, algorithm mechanisms, source-code modules, innovation principles and research experience. Use when: linking knowledge across algorithms, recording how a mechanism transfers between methods, deciding whether a claim is a hypothesis or an attested lesson, preparing legacy knowledge for migration, or exporting knowledge for WorkBuddy/Codex/Gemini/ChatGPT. Do NOT use for: running experiments (use experiment-pipeline), general research-memory updates (use evo-memory), or browsing papers (use paper-navigator)."
allowed-tools: "read_file write_file edit_file think_tool"
metadata:
  author: PD-RW-Experience-Next
  version: '0.1.0'
  tags: [core, knowledge, cross-agent]
---

# Cross-Algorithm Graph

EvoScientist 原生观察只表达“单条经验”，关系仅有 `complements / contradicts / supersedes` 三种，且 `Related Entries` 是自由文本。本技能补一个**薄协议层**：用纯文本 JSONL 记录带类型、证据与置信度的跨算法关系。不修改 EvoScientist 源码。

## 何时使用

- 发现算法 A 的机制 M 可迁移到算法 B，需要留下可检索、可质疑的记录。
- 需要区分“候选/假设/已验证”三种证据等级，避免把未验证推断写成结论。
- 需要把数学理论、算法机制、源码模块、创新原则、科研经验放在同一张图里。
- 需要把知识导出给 WorkBuddy / Antigravity / Codex / Gemini / ChatGPT。

与 `evo-memory` 的分工：`evo-memory` 维护研究周期中的方向/策略记忆；本技能维护**实体之间有类型的关系**。两者通过 `native_observation_id` 互指。

## 节点类型

ID 必须稳定、可公开引用：`THE-*` 数学理论、`ALG-*` 算法、`MOD-*` 源码模块、`PRI-*` 创新原则、`EXP-*` 科研经验、`CASE-*` 案例。

每个节点至少记录：ID、名称、一句话陈述、来源（公开 URL/引文或私有标记）、证据等级、适用条件。节点本体建议存为 Markdown（参照 `knowledge/templates/observation.md`），关系存为 JSONL。

## 边类型

| relation | 含义 |
|---|---|
| `related_to` | 弱相关，无方向性语义 |
| `combines_with` | 两个实体可组合使用 |
| `refines` | B 在 A 基础上改进（不等于替代） |
| `provides_tool_for` | B 为 A 提供工具/实现支撑 |
| `transfers_to` | 机制从 A 迁移到 B |
| `conflicts_with` | 两者结论冲突，需注明条件 |
| `supports` | B 为 A 提供证据支持 |
| `instantiated_by` | 理论 A 由实现 B 实例化 |

完整 schema：`knowledge/schema/cross-algorithm-relations.schema.json`。每条边是**一行 JSON**，必填 `from / to / relation / evidence / confidence / source_scope`；可选 `native_observation_id / legacy_edge_id / note / created_at`。

## 写入协议

1. 先判断证据等级：`candidate`（文献/推断）、`hypothesis`（明确待验证）、`attested`（有可复核实验）。**不得凭一次运行升级为 attested。**
2. 判断 `source_scope`：公开引文用 `public`；涉及私有项目、未发表结果、本地路径一律 `private`。
3. 只在私有数据目录写实际边（默认由 `PD_RW_KNOWLEDGE_DIR` 指定，不在本仓库内）；仓库内只保留 schema 与模板。
4. 若该知识同时值得进入 EvoScientist 记忆，调用 `record_observation_file()` 生成 `O-*` 观察，并把 ID 回填到边的 `native_observation_id`。
5. 追加前按 `(from, to, relation)` 去重；更新已有关系时新增一行并保留旧行，通过 `created_at` 区分版本。

## 读取协议

1. 按节点 ID 过滤出所有边，再按 `relation` 分组。
2. 只把 `confidence=attested` 或 `source_scope=public` 的内容作为可直接引用的依据；`hypothesis` 必须显式标注“未验证”。
3. 需要自然语言结论时，优先读取 `native_observation_id` 指向的观察文件，保留其 `## Evidence` 原文。
4. 输出时列出边的证据等级与来源，禁止把候选写成事实。

## 与旧 v0.6 账本的映射

旧 `knowledge_edges.jsonl` 的 6 种类型按 `MIGRATION.md` 的表格映射；`refines` 不要降级为 `supersedes`，`provides_tool_for` 不要降级为 `complements`。旧条目状态 CANDIDATE/HYPOTHESIS 原样保留，旧库 ATTESTED 数为 0。

## 跨 Agent 导出

- EvoScientist：本技能复制到 `~/.evoscientist/skills/cross-algorithm-graph/` 即可被 `/skill` 加载。
- WorkBuddy：复制到 `~/.workbuddy/skills/cross-algorithm-graph/`。
- Codex / Gemini CLI：以本地 skill 路径加载，或发布后使用 `npx skills add`。
- ChatGPT / Antigravity：上传 `SKILL.md` + schema + 脱敏后的 JSONL 快照。

`SKILL.md` 与 `*.jsonl` 都是纯文本，任何 Agent 都能读取；但只有本仓库的协议规定 ID、证据等级和关系语义，导出时必须一起带上 schema。
