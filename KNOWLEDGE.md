# KNOWLEDGE.md — 知识资产索引

本文件是 **PD-RW-Experience-Next 的知识资产入口**。框架代码来自 EvoScientist 上游、保持原样；知识资产独立存放，可整体搬离、换底层系统或同步上游版本而不受影响。

> 公开边界：本仓库只放 schema、模板、技能说明和公开来源的方法条目。私有科研知识、未发表结果、原始证据、案例库一律放在仓库外的私有目录（见文末“隐私边界”）。

## 1. 三层知识资产

| 层 | 存放位置 | 格式 | 用途 | 由谁维护 |
|---|---|---|---|---|
| A. 框架原生记忆 | `~/.evoscientist/memories/`（默认，可由 `EVOSCIENTIST_DATA_DIR` 改写） | Markdown + YAML frontmatter，`O-*` 文件 | 稳定的经验/观察、画像、项目画像 | EvoScientist 后台 memory worker |
| B. 可复用技能 | `~/.evoscientist/skills/`、`$XDG_CONFIG_HOME/evoscientist/skills`、`<workspace>/skills`、包内 `EvoScientist/skills` | `SKILL.md` + `references/` + `scripts/` | 跨会话、跨 Agent 的研究流程与原则 | EvoSkills 上游 + 本地新增 |
| C. 跨算法知识关系图 | `knowledge/`（本仓库的 schema/模板）+ **私有数据目录**（实际数据） | JSONL 有向边，schema 见 `knowledge/schema/cross-algorithm-relations.schema.json` | 数学理论、算法机制、源码模块、创新原则、科研经验之间的类型化关系 | 本 fork 新增的薄协议层 |

A/B 两层完全来自上游，不修改源码；C 层是本 fork 唯一新增的“缺失能力”：原生观察只支持 `complements / contradicts / supersedes` 三种关系，`Related Entries` 是自由文本，无法表达“机制迁移”“工具支撑”“方法改进”等跨算法关系，也无法做图查询与版本化。

## 2. 目录

```
knowledge/
  schema/cross-algorithm-relations.schema.json   # C 层边的 JSON Schema（无数据）
  templates/relations.jsonl                      # 公开示例边（占位节点）
  templates/observation.md                       # 映射到 A 层的观察模板
  skills/cross-algorithm-graph/SKILL.md          # 可移植技能，任何 Agent 可直接读取
MIGRATION.md                                     # v0.6 → A/B/C 层的迁移方案
HANDOFF.md                                       # 项目状态与交接
```

实际知识数据 **不在本仓库**。推荐私有位置：`D:/workbuddy-work/private-knowledge/relations.jsonl`（或由环境变量 `PD_RW_KNOWLEDGE_DIR` 指定）。仓库内只保留 schema 与示例。

## 3. 与上游格式的对应关系

- A 层观察文件：`---` frontmatter 含 `id / created_at / summary / memory_type / scope / source`，正文为 `## Observation`、`## Why It Matters`、`## Evidence`。ID 由内容哈希生成，不能自定义。示例见 `knowledge/templates/observation.md`。
- `memory_type`：`semantic`（理论/机制/框架）、`procedural`（方法/可操作步骤）、`episodic`（具体经历）。`scope`：`global` / `project`。
- C 层节点 ID 是自己分配的稳定 ID（如 `ALG-XXXX`、`THE-XXXX`），通过边文件的 `native_observation_id` 字段回指 A 层 `O-*`，不覆盖上游 ID。
- B 层技能：`SKILL.md` 的 `name` 必须与目录名一致，`metadata.version` 必须加引号；校验脚本来自 EvoSkills `.github/scripts/validate_skills.py`。

## 4. 跨 Agent 复用方式

| Agent | 读取 B 层技能 | 读取 A/C 层知识 |
|---|---|---|
| EvoScientist | 会话内 `/install-skill <路径或 owner/repo@skill>`，或工具 `skill_manager(action="install", source=...)` | 原生工具 `search_observations` / `read_memory`；C 层按 JSONL 文件读取 |
| WorkBuddy | 复制 `SKILL.md` 到 `~/.workbuddy/skills/<name>/`，作为本地技能加载 | 通过资料库/文件检索读取 Markdown 与 JSONL |
| Codex / Gemini CLI | 官方方式 `npx skills add EvoScientist/EvoSkills`；本 fork 技能按本地路径安装 | 直接读取纯文本 JSONL / Markdown |
| ChatGPT / Antigravity | 以知识文件或项目文件形式上传 `SKILL.md` | 上传导出后的 Markdown/JSONL 快照 |

**最小可移植单元**：`SKILL.md` + `references/`（纯文本、无私有依赖）。所有 Agent 均能读取，但只有 EvoScientist 会自动维护 A 层记忆、只有支持 skill 协议的 Agent 会自动激活 B 层技能。

## 5. 隐私边界（强制）

- 可公开：schema、模板、技能说明、公开论文/仓库来源的机制条目（须保留引文与出处）。
- 禁止进入公开仓库：旧库 13 条 case 条目、含本地绝对路径的 `extra` 字段、原始抓取缓存/运行日志/prompt/费用记录、私有项目派生的 `EXPERIENCE_IMPORT_READY.jsonl` 与 `REUSABLE_MODULES.jsonl`、未发表假设与原始证据。
- 状态语义：旧库 480 条 `CANDIDATE`、28 条 `HYPOTHESIS`、**0 条 `ATTESTED`**；迁移后不得把候选或假设表述为既定结论。
- 许可证：DeepXDE（LGPL-2.1）、部分模块 GPL-3.0 或未标注，ResearchAgent/DS-Agent 无 LICENSE；只引用设计思想，不复制代码进公开仓库。
