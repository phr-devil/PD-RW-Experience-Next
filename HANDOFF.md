# HANDOFF.md — 项目交接

更新时间：2026-12-07（Asia/Tokyo UTC+9）；FORK-02 迁移已完成，见第 8 节。

## 1. Fork 与版本状态

- 目标仓库 `phr-devil/PD-RW-Experience-Next` 原先为**空的非 Fork**（0 分支/提交/标签/发布/Issue/PR）。确认无内容后重命名为 `phr-devil/PD-RW-Experience-Next-Reserved` 保留。
- 随后通过 GitHub 官方 Fork 从 `EvoScientist/EvoScientist` 创建同名新仓库：`isFork=true`，parent=`EvoScientist/EvoScientist`，默认分支 `main`。
- 本地目录 `D:/workbuddy-work/PD-RW-Experience-Next`，`origin` 指向自己的 Fork，`upstream` 指向官方上游。
- 版本：EvoScientist **v0.4.6**，HEAD `512209df8446fe4c4b8db89a073ee64f3dfdb925`（2026-12-05，`release: v0.4.6 (#937)`）；本地含 **892 条上游提交**，Apache-2.0 `LICENSE` 完整保留。发起时与 `upstream/HEAD` 完全一致。
- 官方 EvoSkills 另作只读浅克隆到 `D:/workbuddy-work/.workbuddy/research/EvoSkills`，HEAD `3b675e74`（2026-12-01），**未合并进 Fork**，仅作为可复用技能来源。

## 2. 上游实际能力（代码核查，非文档推断）

**已实现**
- 基于 `create_deep_agent` / LangGraph 的多智能体 CLI：研究、规划、代码、调试、数据分析、写作、调度等 YAML 角色；MCP 支持 stdio/http/sse/websocket 与子代理白名单路由。
- 长期记忆：`~/.evoscientist/memories` 下的 Markdown 观察（`O-*`）+ profile 画像；词法检索（CJK 二元切分 + IDF），后台 worker 从轨迹抽取观察并链接，文件锁 + 原子写 + stub 拒绝。
- AutoSkills：从观察关系图聚类候选 → 生成 `SKILL.md` 提案 → 校验 → 人工审批 → 分档晋升（默认 weekly / REVIEW，AUTO 模式不自动批准 global）。
- Rubric 评分返工闭环、Goal、cron/主动模式、Tavily 网页检索、自定义 OpenAI 兼容端点、HITL 审批与沙箱命令黑名单。
- 通用实验环境：venv + numpy/pandas/matplotlib/scipy，执行走 shell / 代码解释器。

**部分实现 / 依赖外部**
- 文献综述：依赖 EvoSkills 的 `paper-navigator`，仓库内只有示例产出与截图，不是内建引擎。
- 科研角色：YAML `system_prompt`，不是独立实现的专家模型。

**论文宣称但本版本未落地**
- README 引用 `arXiv:2603.08127`（RA/EA/EMA 三智能体、ideation/experimentation memory、idea tree search + Elo、experiment tree search）；源码中无对应模块，全仓无 hypothesis 生成/实验树搜索实现。`CITATION.cff` 只引用软件，不引用论文。
- 论文 §7 自述：仅评估计算型任务、需人类专家验证、物理实验与实验室工作流未覆盖。

结论：v0.4.6 是**成熟的通用科研型编码助手 + 可控记忆/技能演化框架**，不是端到端自动科学家。

## 3. 运行与兼容性验证结果

- 环境：Windows，Python 3.12.10（上游安装脚本固定 3.12），uv 0.13.13；依赖按 `uv.lock --frozen` 安装到仓库外隔离目录 `D:/workbuddy-work/.workbuddy/research/evoscientist-runtime`。
- CLI 真实运行：`python -m EvoScientist --version` → `EvoScientist 0.4.6`；`--help` 正常列出 config/mcp/sessions/server/workspace 等命令组。
- 定向测试：`pytest tests/test_observation_memory.py tests/test_autoskills.py tests/test_skills_manager.py tests/test_autoskills_api.py tests/test_mcp_registry.py tests/test_backends.py tests/test_paths.py` → **1906 passed, 82 skipped, 2 failed**。两例失败为 Windows 缺少创建符号链接特权（`WinError 1314`），非上游代码缺陷；首次运行时的 1913 errors 是系统临时目录权限问题，改用仓库内 TMP 后消失。
- 技能安装实测：从 EvoSkills 本地路径成功安装 `evo-memory / paper-navigator / evomath-tao / paper-graph`，`list_skills` 正确返回 4 项。
- 记忆实测：真实写入一条观察并检索命中，生成 `O-8335ccb6ffc4b5c7.md`，frontmatter 与正文结构符合预期。
- **未做 LLM 真实调用**：当前无本地 OpenAI 兼容端点在 18101/18102/11434/8000 等端口监听，环境变量也无 API key。为避免未授权付费调用，未执行 agent 对话轮次。这是本轮验证的主要缺口。

## 4. 必要修改内容

**零上游源码改动**。Fork 与 `upstream/HEAD` 代码完全一致，便于将来 `git fetch upstream` 直接同步。只新增公开文档与协议层：

- `KNOWLEDGE.md` — 知识资产索引、格式映射、跨 Agent 复用、隐私边界。
- `MIGRATION.md` — v0.6 → 原生记忆/技能/关系图的分阶段迁移方案。
- `knowledge/schema/cross-algorithm-relations.schema.json` — 类型化跨算法边 schema。
- `knowledge/templates/relations.jsonl`、`knowledge/templates/observation.md` — 公开模板。
- `knowledge/skills/cross-algorithm-graph/SKILL.md` — 可移植技能，补原生关系类型不足（保留上游代码不动）。

理由：上游已有 skill/MCP/memory/CLI；缺的只是“类型化跨算法关系 + 统一 ID/schema + 可跨 Agent 读写的纯文本协议”，因此只补这一薄层，并让实际数据留在仓库外。

## 5. 历史知识迁移方案（摘要）

源资产在 `D:/workbuddy-work/workbuddy-experience/FRAMEWORK-01/experience/data/`：`knowledge_entries.jsonl` **508 条**（algorithm_mechanism 275 / framework 111 / research_method 47 / basic_theory 34 / hypothesis 28 / case 13）、`knowledge_edges.jsonl` **210 条**（related_to 118 / combines_with 42 / refines 24 / provides_tool_for 20 / transfers_to 4 / conflicts_with 2）、`update_events.jsonl` 40 条，另有 `LEARN-05` 等批次的假设、审计与原始证据。508/210/28 均已只读核验通过。完整映射、分期与门禁见 `MIGRATION.md`；FORK-01 时未迁移，FORK-02 已完成（见第 8 节），旧项目仍未修改。

## 6. 未解决问题 / 后续任务

1. **模型接入**：需要一个本地 OpenAI 兼容端点或用户授权的 API key，才能做一次真实 agent 轮次验证。配置方式：`EvoSci config set provider custom-openai` + `custom_openai_base_url / custom_openai_api_key / model`，或环境变量 `CUSTOM_OPENAI_BASE_URL / CUSTOM_OPENAI_API_KEY`。
2. ~~关系图落地~~：FORK-02 已在私有库生成 210 条类型化边，Schema 与工具已公开；公开仓库仍不放实际数据。
3. **迁移审批**：28 条假设与 0 条 ATTESTED 的状态语义必须在迁移中保留；私有 case/原始证据不得进入公开仓库。
4. **许可证裁定**：LGPL/GPL/无 LICENSE 来源只可引用设计，需逐条确认后才可公开代码片段。
5. **上游同步节奏**：本 fork 固定在 v0.4.6；后续用 `git fetch upstream && git merge upstream/main` 同步，避免在本地改源码。
6. **Windows 符号链接测试**：如需跑全部 tests，需开发者模式或管理员权限；本轮如实保留 2 例失败证据。

## 7. 可复现命令

```bash
# 安装（仓库外隔离环境）
UV_PROJECT_ENVIRONMENT=<runtime-dir> uv sync --frozen --python 3.12
# CLI
python -m EvoScientist --version
# 定向测试（Windows 需把 TMP/TEMP 指到可写目录）
python -m pytest -q --basetemp=<writable-tmp> tests/test_observation_memory.py tests/test_autoskills.py \
  tests/test_skills_manager.py tests/test_autoskills_api.py tests/test_mcp_registry.py \
  tests/test_backends.py tests/test_paths.py
```

## 8. FORK-02：历史科研资产迁移（已完成）

### 8.1 迁移统计

权威私有库位于 `PD_RW_KNOWLEDGE_DIR` 指定的仓库外目录；旧项目与保护资产未修改。

| 资产 | 迁入数量 | 说明 |
|---|---:|---|
| 知识条目 | **508** | 原始字段、状态、证据等级、适用条件与来源绑定完整保留 |
| 类型化关联 | **210** | 6 种原始关系无损映射，悬空边 0 |
| 权威创新假设 | **28** | 全部 `verification_status=UNVERIFIED`；另 16 条阶段草案为子集，不重复计数 |
| 科研经验 | 21 | 机制经验，独立存储，未强制转 Skill |
| 可复用模块元数据 | 14 | `executable=false`，不是可运行代码 |
| 更新事件 | 40 | 完整溯源 |
| 原生观察 | 397 | 写入 EvoScientist 记忆，ID 回写 `id_map.jsonl` |
| 脱敏公开安全条目 | 369 | 仅在私有库 `exports/sanitized/`，待人工复核后方可外发 |
| 原始抓取缓存 | 104 文件 | 仅记路径与哈希溯源，不复制进公开仓库 |
| 复制的代码/证据/综合认识文件 | 20+ | 私有 `assets/`，含 8 个自研核心模块、3 个 MIT vendor 模块、MIT 许可证、审计报告、冻结哈希、61 论文 + 15 项目记录 |

状态分布：480 `CANDIDATE`、28 `HYPOTHESIS`、**0 `ATTESTED`**；证据等级 A 111 / B 299 / C 71 / D 27。
冻结哈希 8/8 与源一致；迁移后数量、ID 映射、边端点、脱敏校验全部 PASS。

### 8.2 资产组织

- 私有库分层：`ledger/`（条目/边/ID 映射/假设/经验/模块/事件）、`assets/code|evidence|synthesis|raw_records`、`exports/sanitized/`、`reuse/`、`manifest.json`。
- 不把所有知识都变成观察或 Skill：508 条保留结构化账本；397 条进入原生记忆；21 条经验与 14 条模块元数据独立存放。
- 许可证：vendor 三模块 MIT 且随附许可证；8 个自研核心模块许可证未定，仅私有；ResearchAgent/DS-Agent 无 LICENSE，只引用设计；14 条模块元数据未标注许可证，不得称可执行或已验证。

### 8.3 复用验证

- 幂等性：迁移脚本连续运行 4 次，第 3/4 次 `files_changed_this_run=[]`、指纹稳定为 `7f0301ea1990454404b64a32b99d42118860058abf3445b62907cc8e3cc8cd90`，无重复导入。
- 检索：`knowledge/tools/query.py --query "矩阵乘法 强化学习 算法发现"` 返回 AlphaTensor / AlphaEvolve / FunSearch 三条高相关条目；`--scope public` 与 `--id ... --related` 亦验证通过。
- WorkBuddy 实际复用：在私有库 `reuse/demo_2026-12-07.md` 中，把 AlphaTensor 的“可验证搜索 + 自动评估器 + 硬件目标反馈”机制映射到结构化数据基准的特征组合算子搜索，给出固定 `KFold(2,42)` / log-RMSE 的最小验证方案，状态保持 `HYPOTHESIS`，未宣称结果。
- WorkBuddy 内置资料库搜索返回 0 条，ima/腾讯文档/网盘/会议源均不可用；演示使用本地私有库检索工具，未把云端资料库当证据。
- **EvoScientist LLM 后端仍未配置**：无本地 OpenAI 兼容端点、无授权 API key，未执行真实 agent 轮次；离线检索与脚本验证不冒充真实智能调用。

### 8.4 本轮新增公开文件

`knowledge/INDEX.md`（聚合统计与访问方式）、`knowledge/tools/migrate_v06.py`、`knowledge/tools/verify_migration.py`、`knowledge/tools/query.py`。全部为 schema/工具/聚合信息，不含私有数据；上游源码仍零改动。

### 8.5 剩余问题

1. EvoScientist 模型接入仍是主阻塞；配置后应补一次真实 agent 轮次验证。
2. 369 条脱敏导出仍需人工复核后才可对外共享；本轮未上传任何私有知识。
3. 8 个自研核心模块的许可证未定；14 条模块元数据的来源许可证待裁定。
4. 397 条原生观察中 2 条首次因 stub 规则被拒、第二次以去重命中的方式取得 ID；已有记录保留，不重复生成。
5. 28 条假设与 0 条 ATTESTED 的状态必须继续保留，需真实实验回填。

