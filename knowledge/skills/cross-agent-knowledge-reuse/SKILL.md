---
name: cross-agent-knowledge-reuse
description: "Retrieve exactly the mathematical theory, algorithm mechanism, code blueprint, innovation principle, verified lesson or hypothesis needed for the current task, without reading an entire knowledge base. Use when: starting a research or engineering task that could benefit from prior PD-RW/EvoScientist learning, when transferring a mechanism between domains, or when an agent needs evidence and applicability bounds for a claim. Do NOT use for: running experiments (use experiment-pipeline), maintaining memory (use evo-memory), or browsing new papers (use paper-navigator)."
allowed-tools: "read_file think_tool"
metadata:
  author: PD-RW-Experience-Next
  version: '0.1.0'
  tags: [retrieval, cross-agent, evidence, budget-limited]
---

# Cross-Agent Knowledge Reuse

统一入口是 `knowledge/tools/reuse.py`。它把 v0.6 / FORK-03 / FORK-04 三层私有账本合并为一个**按需检索**接口，只返回小批量命中、证据定位与类型化关系。

## 何时使用

- 要设计算法、选基线、写假设或找反例时，先取回相关机制与失效边界。
- 要把某个机制迁移到新领域时，取回原机制的适用条件与证据。
- 任何 Agent 需要“够用的知识”，而不是全库。

## 强制流程

1. **先看清单，确定宿主状态**
   ```bash
   python knowledge/tools/reuse.py --manifest --host <你的宿主名>
   ```
   `TESTED` / `PARTIAL` / `UNTESTED` 是实测标签。**UNTESTED 不得说成兼容**；当前只有 WorkBuddy 本地 CLI 实测通过，EvoScientist 原生读取部分通过（无 LLM 轮次）。

2. **按需检索（默认只允许公开范围）**
   ```bash
   python knowledge/tools/reuse.py --query "结构保持 表示 条件数" --limit 4 --json
   ```
   只有在会话内明确允许读私有库时才加 `--scope all`。输出不得直接外发。

3. **定 ID 取完整记录与证据**
   ```bash
   python knowledge/tools/reuse.py --id F4-E01 --related --scope all --json
   ```
   `--related` 返回类型化边、证据文件、状态演化与原生观察映射。

4. **按资产类别使用，不混同**
   - `reference_knowledge`：数学理论、机制、原则——只作为推理输入。
   - `reference_code`：源码蓝本——**不是可执行、不是已验证**；需自行审阅许可证与路径。
   - `executable_code`：仅当记录显式标记 `executable=true` 且已通过验证。
   - `verified_experience`：有原始日志与固定评估器的真实结果，仍要读适用条件。
   - `innovation_hypothesis`：`HYPOTHESIS / UNVERIFIED / CANDIDATE`，**不得表述为结论**。

## 使用边界

- 不要一次读取 `ledger/*.jsonl` 全库；用 `--query` / `--id` / `--limit`。
- 不要把私有 locator、本地路径、`CASE-*` 或原始证据贴到公开渠道。
- 不要把 `CANDIDATE` 或 `HYPOTHESIS` 升级为 `ATTESTED`；状态演化须有证据与新状态记录。
- 没跑过的宿主不要标记为已兼容；只说“格式可移植、未测试”。

## 与已有技能的分工

- `cross-algorithm-graph`：维护**关系**（写侧）；本技能负责**取用**（读侧）。
- `evo-memory`：研究过程中的方向/策略记忆；本技能取回长期沉淀的可复用资产。
- `paper-navigator`：找新论文；本技能找已学过的东西。

## 验证状态（FORK-04）

- WorkBuddy：实际运行 `--manifest`、`--query`、`--id --related`，并用取回的机制设计了 E1 实验。
- EvoScientist：原生观察写入与上游词法检索实测命中；**真实 agent 轮次因无模型后端未执行**。
- Codex / Gemini CLI / Antigravity / ChatGPT：格式可移植，但本环境未安装/未调用，标记 UNTESTED。
