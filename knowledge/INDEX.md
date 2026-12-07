# 知识资产公开索引（聚合信息，无私有内容）

本仓库只给出迁移后的**聚合统计**和**访问方式**，不包含条目正文、标题、证据文件、本地路径或未发表结果。权威数据在仓库外私有目录，由 `PD_RW_KNOWLEDGE_DIR` 指定。包含 FORK-02 历史迁移与 FORK-03 前沿学习两层，二者独立命名空间、互不覆盖。

## 1. 迁移后统计（FORK-02，2026-12-07）

| 资产 | 数量 | 说明 |
|---|---:|---|
| 知识条目 | 508 | 原始账本完整迁入，状态与证据等级原样保留 |
| 类型化关联 | 210 | 6 种原始关系无损映射，无悬空边 |
| 权威创新假设 | 28 | 全部标记 `UNVERIFIED`；另有 16 条阶段草案，为子集，不重复计数 |
| 科研经验 | 21 | 机制经验，独立存储，不强制转 Skill |
| 可复用模块元数据 | 14 | `executable=false`，仅描述，不是可运行代码或已验证成果 |
| 更新事件 | 40 | 完整溯源 |
| 公开安全检查条目 | 369 | 脱敏导出，供人工复核后对外共享；仍在私有目录 |
| 原生观察 | 397 | 写入 EvoScientist 记忆，ID 回写映射表 |
| 原始抓取缓存 | 104 文件 | 仅记录路径与哈希做溯源，不复制、不公开 |

状态分布：480 `CANDIDATE`、28 `HYPOTHESIS`、**0 `ATTESTED`**。证据等级分布：A 111 / B 299 / C 71 / D 27。

## 2. 资产分层

- **科学知识**：508 条结构化条目 → 私有 ledger；其中 369 条公开安全条目还有脱敏导出。
- **原生记忆**：397 条进入 EvoScientist `memories/observations/`，假设强制带 `[HYPOTHESIS, 未验证]` 标记。
- **类型化关系**：210 条边在私有 ledger 中保留全部原始语义，Schema 见 `knowledge/schema/cross-algorithm-relations.schema.json`。
- **科研经验**：21 条独立存放；不强行转成 Skill。
- **算法代码**：8 个自研核心模块 + 3 个 MIT vendor 模块，仅私有存放；许可证裁定见私有库 `assets/code/LICENSE_AUDIT.md`。
- **综合认识与证据**：审计报告、冻结哈希、来源映射、61 篇论文与 15 个开源项目结构化记录，仅私有。

## 3. 按需检索（跨 Agent 入口）

工具位于本公开仓库 `knowledge/tools/query.py`，复用 EvoScientist 自带的词法排序（ASCII 词 + CJK 二元切分 + IDF），不另造搜索引擎。

```bash
export PD_RW_KNOWLEDGE_DIR=<private store path>
python knowledge/tools/query.py --query "算子学习 PDE" --limit 5
python knowledge/tools/query.py --query "algorithm discovery" --scope public --json
python knowledge/tools/query.py --id <legacy-or-asset-id> --related
```

- `--scope public` 只返回脱敏后可共享条目；默认 `all` 会返回私有 case，输出不得直接外发。
- `--id ... --related` 返回该节点及类型化边，用于追溯算法机制之间的迁移/改进/冲突关系。
- 结果默认只输出标题、ID、状态、证据等级、来源和少量命中片段，不需要读取全库。
- `verify_migration.py` 可只读核验数量、ID 映射、边端点、隐私与幂等指纹。

## 3b. FORK-03 前沿学习层统计（2026-12-07）

| 资产 | 数量 | 说明 |
|---|---:|---|
| 学习条目 | 43 | 来自公开论文/源码的机械机制、理论、原则、失败模式与原创候选 |
| 类型化关联 | 51 | 含 5 条指向 FORK-02 旧库 ID 的新旧连接 |
| 证据绑定 | 32 | 论文/源码/WebFetch 核验记录，含 4 条原创综合（无实验） |
| 可证伪假设 | 8 | 全部 UNVERIFIED，含前提、预期效应与验证器 |
| EvoScientist 原生观察 | 42 | 与 FORK-02 的 397 条并存，来源可区分 |
| 候选 Skill | 2 | 通过官方格式校验，未安装未晋升 |
| Apache-2.0 代码蓝本 | 6 | 仅私有保存，附 commit 与哈希，不声称可执行或已验证 |

状态分布：PUBLISHED 37 / CANDIDATE 1 / HYPOTHESIS 4 / UNIMPLEMENTED_CLAIM 1；`ATTESTED=0`。证据等级 A 22 / B 15 / C 6。

FORK-03 按需检索：

```bash
export PD_RW_KNOWLEDGE_DIR=<private store path>
python knowledge/tools/query_frontier.py --query "不变量 novelty 程序搜索" --limit 5
python knowledge/tools/query_frontier.py --query "proxy evaluator" --scope public --json
python knowledge/tools/query_frontier.py --id F3-N01 --related --json
```

- `verify_frontier.py` 只读核验新层完整性；`ingest_fork03.py` 幂等写入原生记忆。
- 本层不含私有案例、原始证据或未发表结果；原创候选只以聚合统计出现。

## 4. 跨 Agent 使用（FORK-04 统一入口）

```bash
python knowledge/tools/reuse.py --manifest --host <host>
python knowledge/tools/reuse.py --query "<topic>" --limit 4 --json
python knowledge/tools/reuse.py --id <ID> --related --scope all --json
```

`reuse.py` 一次覆盖 v0.6 / FORK-03 / FORK-04 / SCIENCE-LEARN-01/02/03 六层账本（共 **663** 条聚合记录），按资产类别返回小包，默认 `public`，私有读取需显式授权。

| 宿主 | 实测状态（FORK-05） |
|---|---|
| WorkBuddy | TESTED |
| Antigravity | TESTED |
| Codex CLI | PARTIAL（本机 exec helper 1223） |
| EvoScientist | PARTIAL（原生读写通过；无 LLM 轮次） |
| Gemini CLI | NOT_INSTALLED |
| ChatGPT / Gemini Web | EXPORT_ONLY |

详见 `knowledge/guides/CROSS_AGENT_REUSE.md`。

## 4b. FORK-04 聚合统计（无条目正文）

- 新增验证闭环层：5 条记录（3 条窄范围 ATTESTED、1 CANDIDATE、1 HYPOTHESIS）、5 条类型化边、5 条证据、7 条状态演化。
- 公开可复用的规则：知识应优先注入**表示与结构约束**而非答案；代码蓝本不是可执行成果；未验证假设不晋级。原始实验日志、私有账本与实验代码均不在本仓库。

## 4c. SCIENCE-LEARN-01 聚合统计（长期学习首轮，无条目正文）

- 新增长期学习层：16 条公开来源条目、17 条类型化边、16 条证据绑定、16 条原生观察、5 条 `UNVERIFIED` 假设、2 个候选 Skill、1 份伪代码蓝本。
- 主题：测试时缩放协议化、失败反馈方向性负结果、评估器共演化、执行接地科研闭环、形式化证明搜索、持久池回溯、状态空间模型的跨域重解释。
- 全部原创构想保持 `HYPOTHESIS / UNVERIFIED`；本层 `ATTESTED=0`，未做新实验、未晋升技能。
- 复用入口不变：`reuse.py --query` / `--id <ID> --related` 已覆盖该层；候选 Skill 仅存私有目录，未安装。

## 4d. SCIENCE-LEARN-02 聚合统计（下一代架构与数学机制，无条目正文）

- 私有子层：61 条公开来源条目（58 篇近一年论文 + 3 个经典数学根源）、61 条证据绑定、45 条类型化边、8 条 `UNVERIFIED` 假设、61 条原生观察映射、16 项开源框架元数据（14 项许可证已核、2 项未核）、3 个候选 Skill、1 份伪代码蓝本。
- 主题：动态电路与可寻址递归记忆、双时间尺度读出、路由几何与拥塞定价、测试时学习与局部/持续学习、事件驱动与热力学/神经形态计算、最优传输与谱/几何分析的可计算界、逆问题与形式化认证、因果可识别性。
- 与既有层的关系：45 条边含指向 Koopman/Mercer/Kolmogorov 经典根源、SCIENCE-LEARN-01 原则与 FORK-04 实验记录的类型化连接；未改任何冻结层。
- 本层 `ATTESTED=0`；未做新实验、未复制或执行外部源码、未上传私有资产；候选 Skill 均通过 EvoSkills 格式校验但未安装未晋升。

## 4e. SCIENCE-LEARN-03 聚合统计（核心源码与计算机制，无条目正文）

- 私有子层：30 条源码级条目（逐条 WebFetch 读取 raw.githubusercontent.com 核心文件）、30 条证据绑定、36 条类型化边、8 条 `UNVERIFIED` 假设、30 条原生观察映射、30 项框架元数据、15 个最小计算模块蓝本、8 项数值核验记录、3 个候选 Skill。
- 三组类别：递归记忆/状态空间（FLA、Mamba SSD、RWKV、RetNet、LoomFormer、xLSTM、Based、GatedDeltaNet）；新型学习机制（KAN、TTT、ViTTT、local-SSL、PotentialEP、polystep、AdaMEM 等）；神经算子/科学计算/认证与物理启发（SpectralConv、DeepONet、DeepXDE、torchdiffeq、Diffrax、TorchLean、DCP、Norse、SpikingJelly、Lava、eventax、ExSpike、quimb/TensorNetwork 等）。
- 验证状态严格分层：上游源码**已读但未执行**；6 个最小模块（`MOD-S301/304/315/317/323/324`）用独立 numpy 重实现通过性质核验，其余 9 个仅为蓝本；不宣称复现了上游框架。
- 与既有层的关系：36 条边连接本层与 FORK/SCIENCE 早期层；纠错记录：superDeepG 实为 CROWN 几何鲁棒性认证工具而非无梯度学习框架，GLMC 为无标签模型选择而非物理计算框架；若干仓库已迁移/归档/改名，按实测标注。
- 本层 `ATTESTED=0`；未下载模型/数据、未付费、未改冻结层与上游源码；候选 Skill 校验通过但未安装未晋升。

## 5. 发布边界

本仓库只保留 schema、模板、工具、聚合统计与跨 Agent 技能说明。任何条目正文、原始证据、私有路径、case 或未验证假设都不得提交到公开仓库。
