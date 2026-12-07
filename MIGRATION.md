# MIGRATION.md — 旧 Experience v0.6 知识迁移方案（FORK-02 已执行，见 HANDOFF.md 第 8 节）

## 0. 原则

- 源资产只读；旧项目、项目 55/56 及其他保护资产不改。
- 不复制原始证据或未发表结果到公开仓库；只迁“可公开的方法性知识”的脱敏表达。
- 保留证据等级与状态语义：**CANDIDATE ≠ 事实，HYPOTHESIS ≠ 结论，ATTESTED = 0**。
- 不修改 EvoScientist 源码；通过原生 observations、`SKILL.md` 和新增的类型化边文件承接。

## 1. 已核实的源资产

位置：仓库外的旧 Experience 工作树，由 `PD_RW_LEGACY_ROOT` / `PD_RW_STAGING_ROOT` 环境变量指定（实际路径不入公开仓库）。

| 文件 | 内容 | 核验结果 |
|---|---|---|
| `FRAMEWORK-01/experience/data/knowledge_entries.jsonl` | 主账本 JSONL | **508 条**；kind：algorithm_mechanism 275 / algorithm_framework 111 / research_method 47 / basic_theory 34 / hypothesis 28 / case 13；status：CANDIDATE 480 / HYPOTHESIS 28 / ATTESTED 0 |
| `FRAMEWORK-01/experience/data/knowledge_edges.jsonl` | 关系 JSONL | **210 条**；related_to 118 / combines_with 42 / refines 24 / provides_tool_for 20 / transfers_to 4 / conflicts_with 2 |
| `FRAMEWORK-01/experience/data/update_events.jsonl` | 更新事件 | 40 条 |
| `LEARN-03/synthesis/INNOVATION_HYPOTHESES.jsonl`、`LEARN-05/synthesis/INNOVATION_HYPOTHESES.jsonl` | 阶段假设副本 | 各 8 条，**是 28 条的子集，不可相加** |
| `LEARN-05/evidence/KNOWLEDGE_UPDATE_v06.json`、`RELATIONS.json`、`EVIDENCE_AUDIT.json` 等 | 冻结审计 | 76 记录 / 155 引文；8 文件 SHA-256 冻结 |
| `LEARN-05/{papers,algorithms}/*.jsonl`、`work/audit_cache/` | 原始论文/项目记录与抓取缓存 | 61 论文、15 项目，约 11 MB，私有 |
| `_cleanup02_staging/LEARN-04/FINAL_PACKAGE/` | 私有派生 | `EXPERIENCE_IMPORT_READY.jsonl` 21 条、`REUSABLE_MODULES.jsonl` 14 条、`SOURCE_MAP.csv` 35 行 |
| `FRAMEWORK-01/experience/*.py` | 6 个核心模块 + vendor | 可复用设计，许可证需复核 |

远端 `phr-devil/PD-RW-Experience` 只有 v0.2.0a1 代码库，无 v0.6、无知识账本；v0.6 是纯本地冻结状态。

## 2. 目标映射

### 2.1 条目 → 原生观察（A 层）

调用 `EvoScientist.memory.observations.store.record_observation_file()`，字段映射：

| 旧字段 | 新字段 / 位置 |
|---|---|
| `claim` + `title` | `summary`（≤ 一行，避免 stub 规则） |
| `content` + `conditions` | `## Observation` 正文；`conditions` 单列“适用条件” |
| `evidence_grade` + `evidence` + `source_binding` | `## Evidence`（仅保留公开引文/URL，剥离本地绝对路径与未发布内容） |
| `status` | 写入正文首行：`[CANDIDATE]` / `[HYPOTHESIS, 未验证]`；不得省略 |
| `tags` | 写入正文“Retrieval Tags”；A 层无结构化 tag 字段 |
| `kind` | 决定 `memory_type`，见下表 |
| `id` | 不改写新 ID（新 ID 是内容哈希）；在私有 `legacy-id-map.jsonl` 记录 `旧 id → O-*` |
| `scope` | `global`：公开理论/机制/方法；`project`：case、私有派生、含内部路径者 |

`kind → memory_type`：

| kind | memory_type | 说明 |
|---|---|---|
| basic_theory / algorithm_framework | `semantic` | 理论陈述与框架结构 |
| algorithm_mechanism | `semantic`（含可执行步骤时 `procedural`） | 机制解释默认 semantic |
| research_method | `procedural` | 可操作流程 |
| hypothesis | `semantic` | 明确标注未验证 |
| case | `project` scope + `episodic` | 默认私有，不进公开库 |

### 2.2 关系 → C 层类型化边

使用 `knowledge/schema/cross-algorithm-relations.schema.json`，字段：`from / to / relation / evidence / confidence / source_scope / legacy_edge_id / note`。

| 旧 type | 新 relation | 是否同时建 A 层链接 |
|---|---|---|
| related_to (118) | `related_to` | 可选 `complements` |
| combines_with (42) | `combines_with` | 可选 `complements` |
| refines (24) | `refines` | 不映射为 `supersedes`（改进≠替代） |
| provides_tool_for (20) | `provides_tool_for` | 不建，避免语义失真 |
| transfers_to (4) | `transfers_to` | 可选 `complements` |
| conflicts_with (2) | `conflicts_with` | `contradicts` |

原生只支持 `complements / contradicts / supersedes`，因此**完整语义必须留在 C 层**，A 层链接仅作发现入口。

### 2.3 经验/模块 → B 层技能

- 21 条 `MECHANISM_LESSONS_v06` 与 14 条 `REUSABLE_MODULES`：先按主题聚类，再写成 `SKILL.md` 的 `references/lesson-*.md`，不逐条建技能。
- 技能 frontmatter 遵循 EvoSkills 校验规则；`metadata.author` 标注来源，`version` 引号包裹。
- 不把私有源码或 GPL/LGPL 代码复制进技能 `scripts/`；只写设计说明与接口描述。

## 3. 分期与门禁

| 阶段 | 内容 | 门禁 |
|---|---|---|
| P0 预检（本轮已完成） | 只读清点、计数核验、敏感性分级、冻结哈希确认 | 508/210/28 对齐；不写旧项目 |
| P1 脱敏导出 | 生成只读 staging：剔除 13 条 case、本地绝对路径、私有 `extra`、未发布引文 | 逐条输出脱敏 diff，人工确认后才继续 |
| P2 干跑 | 用 `record_observation_file` 在**临时数据目录**生成观察，统计 created/skipped/refused | 拒绝 stub、无重复 summary、状态标记齐全 |
| P3 正式写入 | 写入私有 `EVOSCIENTIST_DATA_DIR`，生成 `legacy-id-map.jsonl` 与类型化边 | 数量校验：条目 ≤508、边 ≤210、私有 case 数为 0 |
| P4 技能沉淀 | 聚类写 `SKILL.md`，用 EvoSkills validator 校验 | frontmatter 通过、无私有路径 |
| P5 发布 | 仅公开 schema/模板/方法条目 | `git status` 复核；私有目录不入仓 |

**回滚**：每阶段写前复制 staging 快照；P3 若发现任何私有字段泄漏立即停止并回滚该批。

## 4. 风险与未决

- `extra.raw` 在 242 条中保留原始记录、266 条为空，已逐字段按路径/键级审阅；正式外发前仍需人工复核。
- 21 条 `extra` 含本地绝对路径、14 条含 `cleanup_package`、21 条含 `archived_path`，必须脱敏。
- 8 条假设与 6 条替代路线未实验验证；不得在公开文档中表述为“已证实”。
- ResearchAgent/DS-Agent 无 LICENSE，DeepXDE LGPL-2.1，部分模块 GPL-3.0/未标注；代码复用需裁定。
- 旧库没有 `ATTESTED` 条目，因此迁移不会自动产生“已验证经验”；后续需真实实验回填。
