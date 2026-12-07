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
  INDEX.md                                      # 聚合统计与访问入口（无私有内容）
  schema/cross-algorithm-relations.schema.json   # C 层边的 JSON Schema（无数据）
  templates/relations.jsonl                      # 公开示例边（占位节点）
  templates/observation.md                       # 映射到 A 层的观察模板
  skills/cross-algorithm-graph/SKILL.md          # 可移植技能，任何 Agent 可直接读取
  tools/migrate_v06.py                           # 幂等迁移脚本（只写私有库）
  tools/verify_migration.py                      # 只读完整性核验
  tools/query.py                                 # v0.6 轻量跨 Agent 检索入口
  tools/ingest_fork03.py                         # FORK-03 学习成果 → EvoScientist 原生记忆（幂等）
  tools/query_frontier.py                        # FORK-03 前沿知识按需检索
  tools/verify_frontier.py                       # FORK-03 账本只读完整性核验
  tools/reuse.py                                 # FORK-04 统一跨 Agent 按需检索入口（FORK-05 实测状态更新）
  tools/export_package.py                        # FORK-05 网页端宿主轻量知识包导出
  skills/cross-agent-knowledge-reuse/SKILL.md    # FORK-04 可移植调用技能（FORK-05 单库+启动器说明）
  guides/CROSS_AGENT_REUSE.md                    # 简明使用指南与宿主实测状态
  guides/LONG_TERM_USE.md                        # FORK-05 长期使用指南（冻结版）
MIGRATION.md                                     # v0.6 → A/B/C 层的迁移方案
HANDOFF.md                                       # 项目状态与交接
```

实际知识数据 **不在本仓库**。FORK-02 已迁入由 `PD_RW_KNOWLEDGE_DIR` 指定的私有库，含 `ledger/`（508 条目、210 边、28 假设、21 经验、14 模块、40 事件、ID 映射）、`assets/`（代码、证据、综合认识、原始记录）、`exports/sanitized/`（369 条脱敏导出）、`reuse/`（WorkBuddy 演示）与 `manifest.json`。仓库内只保留 schema、模板、工具与聚合统计。

## 3. 与上游格式的对应关系

- A 层观察文件：`---` frontmatter 含 `id / created_at / summary / memory_type / scope / source`，正文为 `## Observation`、`## Why It Matters`、`## Evidence`。ID 由内容哈希生成，不能自定义。示例见 `knowledge/templates/observation.md`。
- `memory_type`：`semantic`（理论/机制/框架）、`procedural`（方法/可操作步骤）、`episodic`（具体经历）。`scope`：`global` / `project`。
- C 层节点 ID 是自己分配的稳定 ID（如 `ALG-XXXX`、`THE-XXXX`），通过边文件的 `native_observation_id` 字段回指 A 层 `O-*`，不覆盖上游 ID。FORK-03 使用独立命名空间 `F3-*`，与 v0.6 账本分目录存放，互不覆盖；Schema 已扩展允许 `F3-` 前缀。
- B 层技能：`SKILL.md` 的 `name` 必须与目录名一致，`metadata.version` 必须加引号；校验脚本来自 EvoSkills `.github/scripts/validate_skills.py`。

## 4. 跨 Agent 复用方式

| Agent | 读取 B 层技能 | 读取 A/C 层知识 |
|---|---|---|
| EvoScientist | 会话内 `/install-skill <路径或 owner/repo@skill>`，或工具 `skill_manager(action="install", source=...)` | 原生工具 `search_observations` / `read_memory` 检索 397 条观察；类型化关系仍走 JSONL |
| WorkBuddy | 复制 `SKILL.md` 到 `~/.workbuddy/skills/<name>/`，作为本地技能加载 | 运行 `knowledge/tools/query.py --query ... --json` 按需取回，无需读全库 |
| Codex / Gemini CLI / Antigravity | 官方方式 `npx skills add EvoScientist/EvoSkills`；本 fork 技能按本地路径安装 | 运行同一个纯 Python 检索工具，或读取其 JSON 输出 |
| ChatGPT | 以知识文件或项目文件形式上传 `SKILL.md` | 上传 `exports/sanitized/` 中经人工复核的脱敏快照 |

**按需检索工具**：`knowledge/tools/query.py` 复用上游 `search_documents`（ASCII 词 + CJK 二元切分 + IDF），支持 `--query`、`--scope public`、`--kind`、`--id` 与 `--related`，只输出命中的标题/ID/状态/证据等级/来源/少量片段。默认 `all` 会返回私有 case，输出不得直接外发；对外只能使用 `--scope public`。

**FORK-03 检索工具**：`knowledge/tools/query_frontier.py` 用同一上游排序器检索前沿学习账本，支持 `--query`、`--kind`、`--status`、`--scope public`、`--id ... --related --json`。`--id --related` 同时返回类型化边、证据记录、可证伪假设与原生观察映射，可追溯新旧知识连接。输入仍是纯文本，任何 Agent 都能调用。

**FORK-04 统一入口**：`knowledge/tools/reuse.py` 覆盖 v0.6 / FORK-03 / FORK-04 三层账本（556 条），默认 `--scope public`，私有读取需 `--scope all`；`--host` 会如实报告宿主状态（TESTED / PARTIAL / UNTESTED），不把未测试宿主说成兼容；`--manifest` 给出资产类别计数与宿主实测记录。输出为小批量 bundle，含资产类别、状态、证据、类型化边与状态演化，调用方无需读全库。

**最小可移植单元**：`SKILL.md` + `references/`（纯文本、无私有依赖）。所有 Agent 均能读取，但只有 EvoScientist 会自动维护 A 层记忆、只有支持 skill 协议的 Agent 会自动激活 B 层技能。宿主实测状态见 `knowledge/guides/CROSS_AGENT_REUSE.md`。

## 5. 隐私边界（强制）

- 可公开：schema、模板、技能说明、公开论文/仓库来源的机制条目（须保留引文与出处）。
- 禁止进入公开仓库：旧库 13 条 case 条目、含本地绝对路径的 `extra` 字段、原始抓取缓存/运行日志/prompt/费用记录、私有项目派生的 `EXPERIENCE_IMPORT_READY.jsonl` 与 `REUSABLE_MODULES.jsonl`、未发表假设与原始证据。
- 状态语义：旧库 480 条 `CANDIDATE`、28 条 `HYPOTHESIS`、**0 条 `ATTESTED`**；迁移后不得把候选或假设表述为既定结论。
- 许可证：DeepXDE（LGPL-2.1）、部分模块 GPL-3.0 或未标注，ResearchAgent/DS-Agent 无 LICENSE；只引用设计思想，不复制代码进公开仓库。
- 公开仓库不得包含私有库路径、条目正文、case、原始证据或 `exports/sanitized/` 内容；聚合统计见 `knowledge/INDEX.md`。

## 6. FORK-02 迁移后实际状态

- 508 条全部进入私有 ledger，原始 ID 与资产 ID、原生观察 ID 映射完整；210 条边全部映射且无悬空；28 条假设全部 `UNVERIFIED`；另有 16 条阶段草案为子集。
- 397 条进入 EvoScientist 原生观察（369 条公开安全检查条目 + 28 条假设）；13 条 case 与私有条目只留在 ledger。
- 21 条科研经验、14 条可复用模块元数据、8 个自研核心模块、3 个 MIT vendor 模块、审计报告与冻结哈希分别归类存放；代码不进公开仓库。
- 幂等指纹 `7f0301ea1990454404b64a32b99d42118860058abf3445b62907cc8e3cc8cd90`，连续运行不变；`verify_migration.py` 报告 PASS。
- WorkBuddy 已用 `query.py` 完成一次检索与复用演示（私有库 `reuse/demo_2026-12-07.md`）；EvoScientist LLM 后端未配置，真实 agent 轮次仍阻塞。

## 7. FORK-03 前沿学习层

- 独立私有账本 `fork03/ledger/`：43 条目、51 类型化边、32 证据记录、8 条 UNVERIFIED 假设、42 条原生观察 ID 映射；`fork03/assets/` 保存 6 份 Apache-2.0 代码蓝本（含 commit/SHA-256/NOTICE）、伪代码文档与 2 个候选 Skill；`fork03/reuse/` 保存 WorkBuddy 探索复用演示。
- 状态语义：公开论文/源码事实记 `PUBLISHED`，推断记 `CANDIDATE`，原创未验证记 `HYPOTHESIS`，论文提出但源码缺失记 `UNIMPLEMENTED_CLAIM`；`ATTESTED` 始终为 0。
- A 层增量：42 条新观察以 `source_session_id=FORK-03:<ID>` 写入，与 v0.6 的 397 条并存；`ingest_fork03.py` 可从上游去重结果重建映射而不重复写入。
- B 层候选：`evaluator-first-discovery`、`falsification-gated-memory` 通过 EvoSkills 官方校验，但仅存私有候选目录，**未安装、未晋升**；晋升需过证伪门禁与人工审批。
- 跨 Agent：使用 `query_frontier.py --json` 获取按需结果；`--scope public` 只返回公开文献来源条目，原创候选与失败案例仍留私有库。
- 完整性：`verify_frontier.py` 报告 PASS，指纹 `03d69a98…ca010c`；FORK-02 冻结层指纹 `7f0301ea…cd90` 不受影响。

## 8. FORK-04 验证闭环层

- 私有账本 `fork04/ledger/`：5 条目、5 类型化边（`F4-` 前缀已加入 schema）、5 证据记录、7 条状态演化、4 条原生观察映射。`F4-E01/F4-F01/F4-B01` 为窄范围 `ATTESTED`（grade B），`F4-S01` = CANDIDATE，`F4-N01` = HYPOTHESIS。
- 实验资产在私有 `fork04/experiments/`：`evaluator.py`、`stub_llm_server.py`、`run_experiment.py`、`diagnose_landscape.py` 与 `results/`（原始评估日志、聚合、诊断、试点与稳健条件）。复用 OpenEvolve v0.4.1 commit `49b201e9`，未自研进化框架。
- 关键实测：知识臂（Chebyshev 结构保持表示）最佳误差均值 0.4510 vs 无知识臂 0.9997；迁移误差 2.4448 vs 3.9993；两基共享同一 minimax 最优函数（0.014797），差异来自条件数（98337.91 vs 2.89）。失败与大步长反例同时入库。
- 原生 A 层增量：4 条观察（ID 存于私有映射表），二次运行零新增；`search_observation_files` 实测命中。
- B 层新增：`cross-agent-knowledge-reuse` 技能（EvoSkills 校验 PASS）；未安装到 EvoScientist，未晋升。
- 宿主实测：WorkBuddy TESTED；EvoScientist PARTIAL（无 agent 轮次）；Codex/Gemini CLI/Antigravity/ChatGPT UNTESTED 是 FORK-04 当时的记录；FORK-05 已按实测覆盖更新（见第 9 节）。
- 公开边界：本仓库只有工具、schema、技能与文档；F4 原始日志、私有账本与实验代码均未上传。

## 9. FORK-05 交付层（冻结）

- **单一知识库**：已装宿主（WorkBuddy / Codex / Antigravity）共用 `PD_RW_KNOWLEDGE_DIR` 指向的同一私有库；各宿主只装薄 `SKILL.md` + `LOCAL.md` 指针，不复制账本。私有库自带 `tools/retrieve.sh`、`retrieve.ps1`、`export.sh` 启动器统一设置 env 并转调公开工具（可用 `PD_RW_PYTHON` 覆盖解释器）。
- **宿主实测状态**（见 `reuse.py` HOST_STATUS，随 `--manifest --host` 返回）：WorkBuddy TESTED、Antigravity TESTED（`agy -p` 真实发现 Skill + 检索得 556 条）、Codex PARTIAL（真实调用发现 Skill，本机 exec helper 1223 阻断命令）、EvoScientist PARTIAL（无 LLM 后端）、Gemini CLI NOT_INSTALLED、ChatGPT/Gemini Web EXPORT_ONLY。
- **网页端导出**：`knowledge/tools/export_package.py` 按 `--query` / `--id` 导出任务小包；默认 `public`、白名单字段、带状态语义与禁止外发约定；`--scope all` 仅会话内并打私有标记；实测无本地路径/原始证据泄漏，私有 ID 在 public 下被拒。
- **模型认证**：EvoScientist 支持 API key / custom 端点 / Claude & ChatGPT 订阅 OAuth；本隔离环境无 token、无端点，未做真实模型调用，保留限制；未部署模型、未付费、未提取凭据。
- **长期使用指南**：`knowledge/guides/LONG_TERM_USE.md` 覆盖前沿学习、检索、机制复用、创新探索、结果反馈与五条硬边界。
- 冻结校验：`verify_migration.py` PASS、`verify_frontier.py` PASS（指纹不变）；上游 `EvoScientist/` 源码零改动；未重跑 E1、未改旧账本。

## 10. FINAL 正式运行状态（冻结）

- 集中框架开发结束；稳定交付标签 `fork-05-final`，公开仓库 `origin/main` 为正式运行版本。私有知识库始终在仓库外单份维护，所有宿主通过 `PD_RW_KNOWLEDGE_DIR` 共用。
- **长期入口**：`knowledge/guides/LONG_TERM_USE.md` 覆盖前沿论文学习、先进算法学习、数学机制凝练、算法机制复用、源码复用、原创架构探索、跨 Agent 检索、科研结果反馈；`knowledge/guides/CROSS_AGENT_REUSE.md` 记录宿主实测状态与移植方式。
- **调用纪律**：全局 Skill `cross-agent-knowledge-reuse` 按需触发（相关科研任务才调用），只取命中 bundle，禁止全量读取；CANDIDATE/HYPOTHESIS 不升级，reference_code 只作蓝本。
- **隐私**：公开仓库无私有库绝对路径、无私有条目正文/原始证据/凭据；历史文档中的本机路径已改为环境变量说明，验证脚本不再内置机器默认路径。
- **保留限制（不再重复测试）**：Codex 执行器错误 1223；EvoScientist 无模型后端；Gemini CLI 未安装；网页端手动粘贴导出包；`F4-N01` 未验证；`F3-*` 候选 Skill 未晋升。

## 11. SCIENCE-LEARN-01 长期学习层（首轮）

- 私有子层 `science-learn-01/ledger/`：16 条公开来源条目、17 条类型化边、16 条证据、5 条 `UNVERIFIED` 假设、16 条原生观察映射；`reuse.py` 已注册为第四层，统一检索从 556 增至 **572** 条。
- 学习范围：测试时缩放的三轴形式化与协议化评测；自我修改的方向性负结果；RQGM 纪元化评估器共演化；Co-Scientist 执行接地闭环；AlphaProof Nexus 形式化证明搜索；持久前缀池随机回溯；DGM 开放式档案；HADES 图信号处理重解释 Mamba2；SSD 编译器友好结构与可移植缓存。
- 新增原则：评估器共演化须锚定不可变金标准并擦除陈旧效用；反馈写入须过方向性三分量；协议是结果的一部分；有噪评分下不不可逆剪枝。均标 `PUBLISHED` 来源支撑的原则，不冒充实验结论。
- 可复用成果：两份候选 Skill（`directedness-gated-feedback`、`protocol-indexed-evaluation`，EvoSkills 校验通过、未安装未晋升）与一份伪代码蓝本（外部源码仅记元数据与许可证，未复制、未执行）。
- 原创构想 `S1-H01`～`S1-H05` 全部 `UNVERIFIED`；本层 `ATTESTED=0`，未新增实验、未改冻结层、未改上游源码。
- 复用入口不变：`reuse.py --query` / `--id <ID> --related`；新层条目可通过公开来源检索，假设需 `--scope all`。

## 12. SCIENCE-LEARN-02 长期学习层（下一代架构与数学机制）

- 私有子层 `science-learn-02/ledger/`：61 条公开来源条目（58 篇近一年论文 + 3 个经典根源）、61 条证据绑定、45 条类型化边、8 条 `UNVERIFIED` 假设、61 条原生观察映射、16 项框架元数据；`reuse.py` 注册为第五层，统一检索 572 → **633** 条。
- 学习范围：逐 token 可重连电路、可寻址仿射块记忆与双时间尺度读出、MoE 路由几何与拥塞定价、测试时/局部/持续学习与反向传播替代、事件驱动与神经形态/热力学计算、Sinkhorn 与 TT/RKHS/Hodge/Koopman/谱图理论的可计算界、变分正确算子学习与函数空间认证、逆问题后验采样、因果可识别性、科研审计智能体。
- 新增原则：记忆可档案化并按结构键寻址；局部学习的容量瓶颈是层梯度信息多样性；算子深度应与稳定求解器迭代对齐；证书（函数界、谱界、可识别性条件）应前置于知识准入；梯度不可用时可用 OT 重心前向搜索。
- 可复用成果：3 个候选 Skill（`addressable-recurrent-memory`、`identifiability-gated-causal-claims`、`solver-aligned-operator-design`，EvoSkills 校验通过、未安装未晋升）与 1 份伪代码蓝本；外部源码仅登记公开地址与许可证（14 项许可证已核、2 项未核），未复制、未执行。
- 原创构想 `S2-H01`～`S2-H08` 全部 `UNVERIFIED`；本层 `ATTESTED=0`，未新增实验、未改冻结层与上游源码。

## 13. SCIENCE-LEARN-03 源码学习层（先进算法与计算架构）

- 私有子层 `science-learn-03/ledger/`：30 条源码级条目、30 条证据绑定、36 条类型化边、8 条 `UNVERIFIED` 假设、30 条原生观察映射、30 项框架元数据、15 个最小计算模块蓝本、8 条数值核验记录；`reuse.py` 注册为第六层，统一检索 633 → **663** 条。
- 学习范围：FLA/Mamba/RWKV/RetNet/LoomFormer/xLSTM/Based/GDN 的递归状态与分块核；KAN/TTT/ViTTT/local-SSL/PotentialEP/polystep/AdaMEM 的非标准学习机制；谱卷积、DeepONet、DeepXDE、torchdiffeq、Diffrax、TorchLean、DCP 的科学计算与认证；Norse/SpikingJelly/Lava/eventax/ExSpike/quimb/TensorNetwork 的事件驱动与张量网络。
- 核心认识：递归状态更新可统一为仿射写入模板；分块-递归对拍可作为正确性证书；测试时快权重写入可迁移到算子层；局部学习的瓶颈是梯度预测误差；谱截断尾能量可作为结构先验；精确事件梯度只在稀疏且可根查找时有优势；双层证书可前置为入库门禁。
- 可复用成果：3 个候选 Skill（状态递归统一、事件/代理梯度门禁、证书优先准入，均过 EvoSkills 校验未安装未晋升）与 15 个最小模块蓝本，其中 6 个经独立 numpy 重实现通过性质核验；源码只读未执行，不宣称复现上游框架。
- 纠错：`superDeepG` 实为 CROWN 几何认证、`GLMC` 实为无标签模型选择；仓库迁移/归档与许可证（NVIDIA NC、CC BY-NC-SA、Solderpad HW 2.0、LGPL）按实测标注。原创构想 `S3-H01`～`S3-H08` 全部 `UNVERIFIED`；本层 `ATTESTED=0`。
