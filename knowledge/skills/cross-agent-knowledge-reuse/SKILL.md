---
name: cross-agent-knowledge-reuse
description: "Retrieve exactly the mathematical theory, algorithm mechanism, code blueprint, innovation principle, verified lesson or hypothesis needed for the current task, without reading an entire knowledge base. Use when: starting a research or engineering task that could benefit from prior PD-RW/EvoScientist learning, when transferring a mechanism between domains, or when an agent needs evidence and applicability bounds for a claim. Do NOT use for: running experiments (use experiment-pipeline), maintaining memory (use evo-memory), or browsing new papers (use paper-navigator)."
allowed-tools: "read_file think_tool"
metadata:
  author: PD-RW-Experience-Next
  version: '0.2.0'
  tags: [retrieval, cross-agent, evidence, budget-limited]
---

# Cross-Agent Knowledge Reuse

统一入口是 `knowledge/tools/reuse.py`。它把 v0.6 / FORK-03 / FORK-04 三层私有账本合并为一个**按需检索**接口，只返回小批量命中、证据定位与类型化关系。

## 何时使用（按需触发，不是每次科研任务都调用）

- 仅当当前任务确实需要既有理论、机制、源码蓝本、已验证经验、适用边界或反例时调用。
- 要设计算法、选基线、写假设或找反例时，先取回相关机制与失效边界。
- 要把某个机制迁移到新领域时，取回原机制的适用条件与证据。
- 普通问答、纯执行实验、记忆维护、浏览新论文等任务**不调用**本技能（分别用对应技能或工具）。
- 任何 Agent 需要“够用的知识”，而不是全库：一次只取命中 bundle，**禁止全量读取账本**。

## 调用后的流程（按需触发，非每次必调）

1. **先看清单，确定宿主状态**
   ```bash
   python knowledge/tools/reuse.py --manifest --host <你的宿主名>
   ```
   `TESTED` / `PARTIAL` / `NOT_INSTALLED` / `EXPORT_ONLY` 是实测标签。**未实测不得说成兼容**；实测状态以 `reuse.py` 的 `HOST_STATUS` 和 `--manifest` 返回为准。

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

## FORK-05：单一知识库 + 共享启动器

本机已安装的宿主（WorkBuddy / Codex / Antigravity）**共用同一私有知识库**，通过
`PD_RW_KNOWLEDGE_DIR` 指向同一目录，不复制知识、不建第二份账本。每个宿主安装的
`SKILL.md` 只是薄指针；真正的数据只有一份。

为避开“系统 Python 缺依赖 / 相对路径漂移”，统一调用私有库自带的启动器
（在 `PD_RW_KNOWLEDGE_DIR/tools/` 下）：

```bash
# Bash 宿主（WorkBuddy / Git Bash / Codex）
<KB>/tools/retrieve.sh --manifest --host <宿主名>
<KB>/tools/retrieve.sh --query "<主题>" --limit 4 --json
# PowerShell 宿主
<KB>/tools/retrieve.ps1 --query "<主题>" --limit 4 --json
```

启动器只设置 `PD_RW_KNOWLEDGE_DIR` 并转调本仓库 `knowledge/tools/reuse.py`；
可用 `PD_RW_PYTHON` 覆盖解释器。宿主名会随结果返回**实测**状态，不得照抄 TESTED。
网页端宿主（ChatGPT / Gemini Web）用 `knowledge/tools/export_package.py` 导出按需小包，
不接触完整私有库。

## 与已有技能的分工

- `cross-algorithm-graph`：维护**关系**（写侧）；本技能负责**取用**（读侧）。
- `evo-memory`：研究过程中的方向/策略记忆；本技能取回长期沉淀的可复用资产。
- `paper-navigator`：找新论文；本技能找已学过的东西。

## 验证状态（FORK-05 实测，非格式推断）

- WorkBuddy：TESTED。实际运行 `--manifest`、`--query`、`--id --related`，并用取回的机制设计 E1 实验。
- Antigravity：TESTED。`agy -p` 真实模型调用发现并读取 Skill、运行共享启动器（该次把 rtk 目录临时加入 PATH）。
- Codex CLI：PARTIAL。真实模型调用发现 Skill，但本机 exec helper 报 `ShellExecuteExW ... 1223`，命令未执行成功。
- EvoScientist：PARTIAL。原生观察写入与上游词法检索实测命中；**真实 agent 轮次因无模型后端未执行**。
- Gemini CLI：NOT_INSTALLED（本机无 `gemini` 可执行文件）。
- ChatGPT / Gemini Web：EXPORT_ONLY（网页端不能读本地文件，用按需导出小包）。
- 浏览器端与 Codex / EvoScientist 的限制按实测保留，不再重复测试；状态只在本机有效。
