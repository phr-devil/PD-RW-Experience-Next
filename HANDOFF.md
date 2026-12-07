# HANDOFF.md — 项目交接

更新时间：2026-12-07（Asia/Tokyo UTC+9）；FORK-02 迁移完成（第 8 节），FORK-03 前沿学习完成（第 9 节），FORK-04 跨 Agent 复用与创新闭环完成（第 10 节）。

## 1. Fork 与版本状态

- 目标仓库 `phr-devil/PD-RW-Experience-Next` 原先为**空的非 Fork**（0 分支/提交/标签/发布/Issue/PR）。确认无内容后重命名为 `phr-devil/PD-RW-Experience-Next-Reserved` 保留。
- 随后通过 GitHub 官方 Fork 从 `EvoScientist/EvoScientist` 创建同名新仓库：`isFork=true`，parent=`EvoScientist/EvoScientist`，默认分支 `main`。
- 本地为本仓库工作树，`origin` 指向自己的 Fork，`upstream` 指向官方上游（具体路径由宿主环境决定，不入公开仓库）。
- 版本：EvoScientist **v0.4.6**，HEAD `512209df8446fe4c4b8db89a073ee64f3dfdb925`（2026-12-05，`release: v0.4.6 (#937)`）；本地含 **892 条上游提交**，Apache-2.0 `LICENSE` 完整保留。发起时与 `upstream/HEAD` 完全一致。
- 官方 EvoSkills 另作仓库外只读浅克隆（HEAD `3b675e74`，2026-12-01），**未合并进 Fork**，仅作为可复用技能来源。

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

- 环境：Windows，Python 3.12.10（上游安装脚本固定 3.12），uv 0.13.13；依赖按 `uv.lock --frozen` 安装到仓库外隔离运行时目录（路径由宿主环境决定）。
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

源资产在仓库外的旧 Experience 工作树（路径由宿主环境决定，见 `MIGRATION.md` 的变量约定）：`FRAMEWORK-01/experience/data/` 下 `knowledge_entries.jsonl` **508 条**（algorithm_mechanism 275 / framework 111 / research_method 47 / basic_theory 34 / hypothesis 28 / case 13）、`knowledge_edges.jsonl` **210 条**（related_to 118 / combines_with 42 / refines 24 / provides_tool_for 20 / transfers_to 4 / conflicts_with 2）、`update_events.jsonl` 40 条，另有 `LEARN-05` 等批次的假设、审计与原始证据。508/210/28 均已只读核验通过。完整映射、分期与门禁见 `MIGRATION.md`；FORK-01 时未迁移，FORK-02 已完成（见第 8 节），旧项目仍未修改。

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

## 9. FORK-03：前沿算法与科研创新机制深度学习（已完成）

### 9.1 实际学习范围与成果

- 深读 AlphaEvolve（arXiv:2506.13131 + 数学续作 2511.02864）、ShinkaEvolve（2509.19349 + 本地源码 commit `c8690823`）、OpenEvolve（本地源码 commit `49b201e9`，v0.4.1）、AI Scientist v1/v2（2408.06292 / 2504.08066）、EvoScientist 论文（2603.08127），重点是**发现机制**而非功能清单。
- 检索 2026-06-07～12-07 的前沿成果，逐条 WebFetch 核对 arXiv 摘要页；剔除 1 篇已撤稿预印本（2608.24098）与 1 条日期自相矛盾的记录（2611.08502）。
- 新增独立 FORK-03 私有账本：**43 条目、51 条类型化边、32 条证据绑定、8 条可证伪假设、42 条 EvoScientist 原生观察、2 个候选 Skill、6 份 Apache-2.0 代码蓝本、1 份伪代码文档**。
- FORK-02 冻结账本未改动：`verify_migration.py` 仍 PASS，指纹 `7f0301ea…cd90`；FORK-03 指纹 `03d69a98…ca010c`。

### 9.2 先进数学与算法机制（要点）

- AlphaEvolve：程序库受 MAP-Elites/岛屿启发；Flash 广度 + Pro 突破；评估器级联；多指标改善单目标靠 prompt 多样性；**演搜索启发式而非直接演解**；4×4 复矩阵 48 次乘法、Borg 0.7%、kissing 592→593。
- ShinkaEvolve：幂律父代采样 `p∝(i+1)^-α` / 加权 `σ(λ(F−median))/(1+N)`；新颖性拒绝采样（余弦 >0.95 + LLM 复核）；非对称 UCB 模型路由；meta-scratchpad。150 样本圆填充 SOTA。
- OpenEvolve 源码实证：MAP-Elites 分箱与岛屿迁移确有实现（`database.py`）；**更正**：`selection.py` 只有接口 dataclass，无 elite/diverse 公式；v0.4.1 `coevolution` 演化群体而**不是**评估器。
- AI Scientist v2：57 节点四阶段树搜索、预算即机制；真实 workshop 论文 6.33/10，代码审查发现 57% 训练/测试重叠而内部评审未发现。
- 近六月理论：全纯算子 minimax 率 `n^{-2κ²/(2κ²+1)}`；DP-PAC-Bayes 维度无关证书；认证增强泛化界；验证视界不可能三角；Janus 代理评估器共演化（59.1% 更少真实评估）；FGSE 证伪门禁；NHMO/Equation Recast 的算子空间重参数化。

### 9.3 可复用代码与候选技能

- 保存 6 份 Apache-2.0 蓝本（OpenEvolve `selection.py`/`population.py`/`novelty_judge.py`；ShinkaEvolve `tournament.py`/`island_sampler.py`/`bandit_state.py`），附 commit、SHA-256 与声明：仅作蓝本，**不是本项目可执行或已验证成果**。
- 2 个候选 Skill：`evaluator-first-discovery`、`falsification-gated-memory`，均通过 EvoSkills 官方校验器；状态 CANDIDATE，**未安装、未晋升**。

### 9.4 下一代算法构想（全部 HYPOTHESIS/C，未验证）

- `F3-N01` IGCEPS：novelty 改为数学不变量距离，代理评估器与程序共演化，代理误差界进入准入。
- `F3-N02` CPE：代理输出区间上界，只有上界不足时才真实评估。
- `F3-N03` FGS-ME：经验先写成可证伪四元组，过三探针才进 global skills。
- `F3-N04` HNOS：只在保持全纯/规范等价的变换子群内生成候选算子。
- 八条假设均含前提、预期效应与验证器；`ATTESTED=0` 保持不变。

### 9.5 复用验证与证据局限

- `query_frontier.py` 四类检索通过（不变量 novelty、代理评估器、假设过滤、`--id --related` 追溯新旧连接）；WorkBuddy 完成一次真实检索 + 科研复用演示，产出 IGCEPS 最小可证伪实验设计（私有 `reuse/demo_2026-12-07.md`）。
- 观察入库三次运行最终 `created=0 / skipped=42`，无重复；首次映射器误读 TypedDict 导致 ID 为 null，已从上游去重结果重建，未新增重复观察。
- **EvoScientist LLM 后端仍未配置**：未执行真实 agent 轮次，未产生付费调用；原创架构与跨域迁移均未实验验证。


## 10. FORK-04：跨 Agent 复用与科研创新闭环（已完成）

### 10.1 跨 Agent 复用能力（实测）

- 新增统一入口 `knowledge/tools/reuse.py`：一次 CLI 覆盖 v0.6 / FORK-03 / FORK-04 三层账本（共 **556** 条：508 + 43 + 5），复用上游 `search_documents` 排序器；支持 `--query / --id / --related / --scope / --limit / --host / --manifest`。默认 `public`，私有读取必须显式 `--scope all`。
- 输出是**按需小包**：资产类别、状态、证据等级、来源、命中片段、类型化边、证据、状态演化与原生观察映射；调用方无需读全库。
- 宿主状态按实测标注：**WorkBuddy = TESTED**（本地 CLI 实跑，并用检索结果设计 E1）；**EvoScientist = PARTIAL**（原生观察写入 + `search_observation_files` 命中，无 LLM 轮次）；**Codex / Gemini CLI / Antigravity / ChatGPT = UNTESTED**（仅格式可移植，未安装/未调用）。未把未测试宿主标为兼容。
- 新增可移植技能 `knowledge/skills/cross-agent-knowledge-reuse/SKILL.md`（EvoSkills 官方校验器 PASS）与简明指南 `knowledge/guides/CROSS_AGENT_REUSE.md`。
- 资产分类：`reference_knowledge` 520、`innovation_hypothesis` 33、`verified_experience` 3；代码蓝本一律 `reference_code`，不冒充可执行。

### 10.2 对照实验 E1：多项式预条件器设计

- 问题：固定 SPD 矩阵（120 维，谱区间 [0.60057, 3.99943]，条件数 6.66），搜索 6 系数多项式 `p` 最小化 `max|1−λp(λ)|`。评估器只用公开数学量，另有探针网格、PCG 迭代与 2.5 倍谱缩放迁移指标。
- 复用成熟工具：**OpenEvolve v0.4.1（commit `49b201e9`）**负责岛屿/MAP-Elites/评估；因无 LLM 端点，注入本地确定性 OpenAI 兼容变异桩（两臂共用同一生成器与随机流）。**不是**自研进化框架，也**不是** LLM 发现实验。
- 三臂：无知识增强（无约束单项式系数）、知识增强（仿射不变 Chebyshev 基，来自 `F3-N04`/`F3-T11`）、强基线（SciPy `linprog` minimax，两基各一个）+ 平凡基线。
- 预算：每臂每 seed 200 次评估 × 5 seed；另有 40 迭代试点、生成器缺陷修订版与大步长 0.30 稳健条件（3 seed）。
- 主结果：知识臂最佳误差均值 **0.4510**、最小值 0.3402；无知识臂 **0.9997**（5 seed 全部停在初始解）；迁移误差 **2.4448 vs 3.9993**。大步长条件下知识臂 0.7276，优势缩小但未反转。两臂均未达 minimax 下界 **0.014797**，达阈值 0.05 的成功率均为 0。
- 机制诊断（E1b）：两基最优函数为同一函数（最大差 1.34e−13，minimax 误差相同）；基矩阵 2-范数条件数 **98337.91 → 2.89**；σ=0.02 扰动下单项式误差中位数 58.03、Chebyshev 0.194。结论：知识改善的是**搜索地形**，不是可达函数类。
- 失效边界：只传新谱区间仍留 1.537 误差（λp≈2.5），必须同时把系数除以尺度才回到 0.0148；硬编码旧区间误差 3798.67。探针网格与搜索网格误差差 ~1e−7，本任务未发现网格过拟合。

### 10.3 反馈学习与状态演化

- 新增私有 `fork04/ledger/`：5 条目、5 类型化边、5 证据记录、7 条状态演化记录；`F4-E01/F4-F01/F4-B01` 在**窄范围内**记 `ATTESTED`（证据等级 B），`F4-S01` = CANDIDATE，`F4-N01` = HYPOTHESIS。
- `F3-N04`、`F3-H01` 经复核**保持原状态**，不因单项实验晋级；`F4-E01 → F3-N04` 的边置信标为 `hypothesis`。
- 4 条真实结果/边界/原则写入 EvoScientist 原生观察（ID 见私有映射表）；二次运行零新增，幂等。
- F4 边通过 JSON Schema 校验（`F4-` 前缀已加入 schema）；新技能通过 EvoSkills 校验器。

### 10.4 必要修改与剩余限制

- **上游源码仍零改动**；新增公开文件：`knowledge/tools/reuse.py`、`knowledge/skills/cross-agent-knowledge-reuse/SKILL.md`、`knowledge/guides/CROSS_AGENT_REUSE.md`；更新 `knowledge/schema/cross-algorithm-relations.schema.json`、`HANDOFF.md`、`KNOWLEDGE.md`、`knowledge/INDEX.md`。
- 限制：无模型后端，未做真实 EvoScientist agent 轮次；E1 只用一个数学问题与确定性变异桩，不能外推到 LLM 搜索；`F4-N01` 未验证；两臂都未达 minimax 下界；原始日志与私有账本未上传公开仓库；未产生付费调用。

## 11. FORK-05：跨 Agent 部署与正式交付（已完成，交付冻结）

### 11.1 宿主真实安装与部署

先实测“是否安装”，再谈接入；纠正了此前把 Codex/Antigravity 标为“未安装”的推断：

| 宿主 | 实测安装 | Skill 安装位置 | 部署状态 |
|---|---|---|---|
| WorkBuddy | 本会话宿主 | `~/.workbuddy/skills/cross-agent-knowledge-reuse/` | **TESTED** |
| Antigravity | `agy` 1.5.20，`~/.gemini/bin/agy.exe` | `~/.gemini/config/skills/cross-agent-knowledge-reuse/` | **TESTED** |
| Codex CLI | `codex` 0.162.1，`AppData/Local/Programs/OpenAI/Codex` | `~/.codex/skills/cross-agent-knowledge-reuse/` | **PARTIAL** |
| EvoScientist | 隔离运行时 0.4.6 | 原生 observation 工具（无 LLM 后端） | **PARTIAL** |
| Gemini CLI | 无 `gemini` 可执行文件 | 无（`.gemini` 属 Antigravity） | **NOT_INSTALLED** |
| ChatGPT / Gemini Web | 网页端不能读本地文件 | 仅按需导出小包 | **EXPORT_ONLY** |

**单库原则**：三台已装宿主只装薄 `SKILL.md` 指针 + `LOCAL.md`（本机说明），共用 `PD_RW_KNOWLEDGE_DIR` 指向的**同一私有库**；没有复制账本、没有第二份知识。所有宿主检索统一走私有库自带启动器 `retrieve.sh` / `retrieve.ps1`（设置 `PD_RW_KNOWLEDGE_DIR` + 转调 `knowledge/tools/reuse.py`，可用 `PD_RW_PYTHON` 覆盖解释器），绕开“系统 Python 缺 pydantic”与相对路径漂移。EvoSkills 官方校验器对两个技能均 PASS。

### 11.2 真实验证（不是格式兼容推断）

- **WorkBuddy TESTED**：本会话用共享启动器跑通 `--manifest`（556 条）与 `--id F4-E01 --related --scope all`（4 边 / 2 证据 / 1 状态演化，caller=workbuddy TESTED），并把结果用于科研判断。
- **Antigravity TESTED**：`agy -p` 一次真实模型调用，发现并读取 `~/.gemini/config/skills/cross-agent-knowledge-reuse/SKILL.md`，运行共享启动器返回 `records=556`；该次调用把 rtk 目录临时加入 PATH 以通过其 PreToolUse 钩子（未改任何宿主配置）。
- **Codex PARTIAL**：`codex exec` 真实模型调用（gpt-6-astra，17,100 tokens）成功发现 Skill 于 `~/.codex/skills/...` 并尝试运行共享命令；但本机执行器报 `ShellExecuteExW failed to launch setup helper: 1223`，未取回检索结果——如实保留 PARTIAL，不升级。
- **EvoScientist PARTIAL**：CLI `--version` = 0.4.6；`git diff upstream/main -- EvoScientist/` 为空（源码零改动）。无模型后端，无真实 agent 轮次。
- **冻结层未动**：`verify_migration.py` = PASS（508 条 / 210 边 / 480 CANDIDATE / 28 HYPOTHESIS / 0 ATTESTED），`verify_frontier.py` = PASS（指纹 `03d69a98…ca010c`）。未重跑 E1、未改旧账本。

### 11.3 网页端轻量导出

- 新增 `knowledge/tools/export_package.py` + 私有侧 `tools/export.sh`：按 `--query` / `--id` 导出**任务小包**（理论/机制/蓝本/已验证经验/证据指针），默认 `public`、白名单字段、带状态语义与“不外发”约定。
- 私密挡位：`--scope all` 仅会话内使用，包首部打 `⚠ 私有范围导出`；`CASE-*`、`extra.raw`、本地绝对路径、原始证据文件一律不导出。
- 实测：public 查询包 2102 字符、public ID 包 948 字符、private ID 包 1291 字符；对全部样本包做泄漏扫描（盘符路径 / legacy_root / staging_root / extra_raw 等）→ **NO LEAKAGE**。私有 F4-E01 在 public 模式下被正确拒绝。

### 11.4 模型认证核查（复用合法订阅，不擅自付费）

- 代码/文档核实 EvoScientist 支持的认证：API key、`custom-openai` / `custom-anthropic` 端点、Claude Pro/Max OAuth（ccproxy）、ChatGPT Plus/Pro OAuth（`EvoSci login chatgpt`），配置见 `docs/recipes/subscription-oauth.md` 与 `docs/guides/custom-endpoints.md`。
- 本隔离环境：无 `~/.config/evoscientist/`、无 `chatgpt.json`/OAuth token、无 18101/18102/11434/8000 本地端点、`OPENAI_API_KEY` 等未设置。
- 结论：**无法完成 EvoScientist 真实模型调用**，保留该限制；未部署大模型、未付费、未提取任何凭据。现有 Codex/Antigravity 订阅只用于其上自有 Skill 验证，不转借给 EvoScientist。

### 11.5 本轮新增/更新公开文件

新增：`knowledge/tools/export_package.py`、`knowledge/guides/LONG_TERM_USE.md`。
更新：`knowledge/tools/reuse.py`（HOST_STATUS 按实测重写）、`knowledge/skills/cross-agent-knowledge-reuse/SKILL.md`（单库+启动器）、`knowledge/guides/CROSS_AGENT_REUSE.md`、本文件、`KNOWLEDGE.md`。
私有侧（不入仓）：`private-knowledge/tools/{retrieve.sh,retrieve.ps1,export.sh}`、三宿主 `LOCAL.md`、`exports/web_packets/` 演示包。

### 11.6 冻结交付

- 公开仓库相对 `upstream/main` 仅新增文档/schema/模板/技能/工具；`EvoScientist/` 源码零改动。
- **交付版本**：FORK-05 全部公开改动作为一个提交发布，稳定标签 `fork-05-final`（见第 12 节）。后续同步上游用 `git fetch upstream` 并只在公开文档层叠加，不碰源码。
- 剩余限制：EvoScientist 无模型后端；Codex 命令执行受本机 exec helper 1223 阻断；Gemini CLI 未安装；网页端需手动粘贴导出包；`F4-N01` 等原创假设仍未验证；私有账本/日志/凭据未上传。

## 12. FINAL｜正式运行状态（2026-12-07）

- **正式运行**：集中框架开发结束，交付稳定版本 `fork-05-final`（`origin/main`）。此后只按长期指南使用与按需反馈，不再扩展框架、不重跑 E1、不改上游源码。
- **提交范围**：FORK-05 尚未提交的公开文件一次性提交并推送；提交前逐项核查，公开仓库不含私有账本条目、原始科研证据、凭据、私有库绝对路径或本机用户目录。历史文档中的本机绝对路径已改为环境变量/占位说明。
- **指南覆盖复核**：`knowledge/guides/LONG_TERM_USE.md` 逐项覆盖前沿论文学习、先进算法学习、数学机制凝练、算法机制复用、源码复用、原创架构探索、跨 Agent 检索、科研结果反馈，并保留五条硬边界。
- **全局 Skill 复核**：`cross-agent-knowledge-reuse` 的 frontmatter description 明确“按需取用、够用即止”，正文写明仅相关科研任务触发、普通问答/纯执行/记忆维护/新论文浏览不调用，禁止全量读取账本；三台已装宿主的 Skill 副本与公开仓库同源，宿主私有说明仅留在宿主本机 `LOCAL.md`。
- **正式使用入口**：
  - 跨 Agent 检索：`bash "$PD_RW_KNOWLEDGE_DIR/tools/retrieve.sh" --query "<主题>" --limit 4 --json`（PowerShell 用 `retrieve.ps1`；`--manifest --host <宿主>` 看实测状态；`--id <ID> --related` 取完整 bundle）。
  - 网页端：`bash "$PD_RW_KNOWLEDGE_DIR/tools/export.sh" --query "<主题>" --out packet.md`，把任务小包粘贴进网页，不给整库。
  - 研究反馈：真实结果写入仓库外 `fork04` 风格账本，用 `ingest_native.py` 幂等回灌原生观察；假设不自动晋升。
- **剩余限制（保留，不再重复测试或额外开发）**：Codex 本机 exec helper `ShellExecuteExW ... 1223` 阻断命令执行；EvoScientist 无模型后端/无 token/无端点，未做真实 agent 轮次；Gemini CLI 未安装；ChatGPT/Gemini Web 需手动粘贴导出包；`F4-N01` 等原创假设未验证；`F3-*` 候选 Skill 未晋升。

## 13. SCIENCE-LEARN-01｜长期科研学习首轮（2026-12-07）

- 继承 `fork-05-final` 与 556 条知识；先查重再学习，确认测试时缩放、自我改进、形式化证明、新序列架构等主题在 556 条中无实质覆盖。
- 逐条 WebFetch 核对 9 篇一手来源（arXiv 摘要页 + 代码地址），剔除仅二次报道支撑的数值或降级证据等级；新增 16 条条目、17 条类型化边、16 条证据、5 条可证伪假设、16 条原生观察、2 个候选 Skill、1 份伪代码蓝本；统一检索达 572 条。
- 核心认识：`TTS` 的标量预算不可比；失败反馈不必然定向修复；受控评估器共演化须锚定金标准并擦除旧效用；执行接地闭环可用日志门禁杜绝无证据论文；形式化验证把放大器从模型置信变成可检查证明；有噪评分下不应不可逆剪枝。
- 下一代构想 `S1-H01`～`S1-H05` 全部 `UNVERIFIED`，写明前提、预期效应、验证器与反例条件；本轮未做实验、未改冻结账本、未改上游源码、未付费。
- 本轮对公开仓库只改检索注册与聚合文档（`reuse.py`、`KNOWLEDGE.md`、`knowledge/INDEX.md`），未提交；私有知识、候选技能与蓝本只在仓库外单份保存。

## 14. SCIENCE-LEARN-02｜下一代计算架构与数学机制深度学习（2026-12-07）

- 继承 572 条知识；先查重再学习，按架构 / 数学理论 / 学习机制 / 物理与生物启发 / 科学计算与因果五组并行调研，逐条核验一手来源（arXiv 摘要页、官方仓库与许可证页），抽查关键论文原文一致性。
- 新增私有层：61 条条目（58 篇近一年论文 + 3 个经典数学根源）、61 条证据、45 条类型化边、8 条可证伪假设、61 条原生观察（第二次入库 `created=0`，幂等）、16 项框架元数据、3 个候选 Skill、1 份伪代码蓝本；统一检索 572 → **633** 条。
- 核心数学机制：逐 token 矩阵记忆的电路重连；仿射块转移缓存 + 几何检索的状态重组；双时间尺度快/积分状态；路由的 EMA 相对坐标与拥塞定价；Sinkhorn 的 O(1/k) 锐收敛；结构化 TT 子空间嵌入的线性维数；Mercer 谱化后的坐标收缩风险；Koopman 生成元的 Toeplitz 滤波与有限秩逆；Hodge 谱的 Mosco 收敛；Hopfield Gram 谱分岔判据；残差—误差范数等价与函数空间界传播；可识别性的 spark/非负性条件。
- 跨领域认识：记忆可从「单一压缩状态」改为「可寻址的转移档案」；局部学习规则的瓶颈是层梯度信息多样性而非优化器；求解器对齐的深度只降截断误差；形式化与谱证书应作为知识准入而非事后校验；因果声明必须先过可识别性前置检查。
- 下一代构想 `S2-H01`～`S2-H08` 全部 `UNVERIFIED`，均含前提、预期效应、验证器与反例条件；本轮未做实验、未复制或执行源码、未改冻结账本与上游源码、未付费。
- 公开仓库改动：检索注册 `reuse.py` 与聚合文档 `HANDOFF.md` / `KNOWLEDGE.md` / `knowledge/INDEX.md`；本轮与上一轮未提交项一并提交推送，私有条目正文、原始证据、许可证明细、候选技能与蓝本均不入库。

## 15. SCIENCE-LEARN-03｜先进算法源码学习与计算架构重构（2026-12-07）

- 继承 633 条知识；从论文级积累转向源码级学习，四组并行读取 30 个框架的核心 raw 源文件（Triton 分块核、选择性扫描、RWKV 时间混合、RetNet 保留、xLSTM 稳定化、Taylor 特征、TTT 闭式写入、KAN 样条、局部学习、EP、OT 粒子步、谱卷积、DeepONet、DeepXDE、伴随求解、形式化证书、LIF/事件梯度、硬件事件压缩、张量网络等），抽查 GatedDeltaNet `chunk.py` 与 NeuralOperator `spectral_convolution.py` 原文一致性。
- 新增私有层：30 条源码级条目、30 条证据、36 条类型化边（schema PASS）、8 条 `UNVERIFIED` 假设、30 条原生观察（二次入库 `created=0`，幂等）、30 项框架元数据、15 个最小计算模块、8 条数值核验记录、3 个候选 Skill（均过 EvoSkills 校验、未安装未晋升）；统一检索 633 → **663** 条。
- 验证边界：上游源码只读未执行；6 个最小模块经独立 numpy 重实现通过性质核验（delta 擦写恢复、纯衰减、20k 步归一化稳定、rFFT 截断能量与 Parseval、LIF 复位不变量、Bernstein 区间覆盖、Sinkhorn 双随机收敛），其余 9 个仅蓝本；不宣称复现上游框架。
- 跨架构认识：递归状态可统一为 `S'=α⊙S+β·erase(S,k,v)·k^T`，差异只在衰减形状、擦写项和归一化；门控 delta 与 RWKV7 同属 erase-then-write；求解器/证书/可识别性检查应前置为知识准入；事件精确梯度与代理梯度不可混用同一损失解释。
- 纠错与边界：superDeepG 是 CROWN 几何鲁棒性认证工具（非无梯度学习框架），GLMC 是无标签模型选择（非物理计算框架）；Mamba2 已并入 mamba 主仓、若干旧仓库 404/迁移/归档；NVIDIA NC 与 CC BY-NC-SA 许可不可直接商用。
- 下一代构想 `S3-H01`～`S3-H08` 全部 `UNVERIFIED`，均含前提、预期效应、验证器与反例条件；未下载模型/数据、未付费、未改冻结账本与上游源码。
