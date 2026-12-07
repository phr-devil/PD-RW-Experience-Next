# 长期使用指南（FINAL 正式运行版）

本系统 = **EvoScientist v0.4.6 上游源码（零改动）** + 一层独立的知识协议/工具 + **仓库外单一私有知识库**。
框架可随上游升级；知识资产不随代码走。所有宿主共用这一份私有库，不复制、不建第二账本。
集中框架开发已结束；本指南是长期运行入口，稳定交付标签见 `HANDOFF.md` 第 12 节。

## 0. 一次性环境

```bash
# 私有库根目录由宿主本机环境设置；实际绝对路径不进入公开仓库
export PD_RW_KNOWLEDGE_DIR="<本机私有库绝对路径>"
# 统一解释器（系统 Python 缺 pydantic，必须用隔离运行时）
LAUNCH="$PD_RW_KNOWLEDGE_DIR/tools/retrieve.sh"      # Bash 宿主
# $PD_RW_KNOWLEDGE_DIR/tools/retrieve.ps1            # PowerShell 宿主
```

先确认宿主与记录规模：`bash "$LAUNCH" --manifest --host <宿主名> --json`。
`--host` 返回的是**实测**状态（TESTED/PARTIAL/NOT_INSTALLED/EXPORT_ONLY），不是承诺。

## 1. 前沿论文学习 / 先进算法学习 / 数学机制凝练

- **论文**：走 `paper-navigator` 找新论文；FORK-03 已有 43 条前沿条目 + 51 类型化边，先查再读新论文，避免重复。
- **算法**：AlphaEvolve / ShinkaEvolve / OpenEvolve / AI Scientist 系列的机制蓝本与适用条件在 FORK-03 账本（`fork03/assets/`，带 commit/SHA-256/NOTICE）；先取回机制与失效边界，再决定借鉴。
- **数学机制**：用 `evomath-tao` 与条件数 / 谱结构 / 重参数化等已凝练条目做推理输入；只提炼可迁移机制，不复制受许可证限制的代码。
- 学习成果进入 FORK-03 私有账本（`fork03/ledger/`），原创未验证的一律 `HYPOTHESIS`，不写 `ATTESTED`。
- 状态语义：`PUBLISHED`=公开来源事实，`CANDIDATE`=候选，`HYPOTHESIS/UNVERIFIED`=未验证，`ATTESTED`=固定评估器 + 原始日志支撑。

## 2. 知识检索（所有科研任务的第 0 步）

```bash
bash "$LAUNCH" --query "结构保持 表示 条件数" --limit 4 --json          # 默认 public
bash "$LAUNCH" --query "..." --scope all --json                          # 仅会话内私有读
bash "$LAUNCH" --id F4-E01 --related --scope all --json                  # 取完整记录 + 边 + 证据 + 状态演化
```

- 默认 `public`；`--scope all` 的输出不得外发。
- 一次只取命中 bundle，不整库读 `ledger/*.jsonl`。
- 资产类别：`reference_knowledge`（推理输入）、`reference_code`（蓝本，非可执行）、`verified_experience`（带适用条件）、`innovation_hypothesis`（待验证）、`executable_code`（显式验证过才能运行）。

## 3. 算法机制复用与源码复用

- 复用机制时先取回原机制的**适用条件与失效边界**（`--id <ID> --related` 的边与证据），再决定迁移。
- 机制迁移 ≠ 结论迁移：知识臂 E1 改善的是搜索地形（条件数 98337.91→2.89），不是可达函数类；跨问题必须重新验证。
- 已验证经验（如 F4-E01）引用数值时必须带适用条件与评估器口径。
- **源码复用**：`reference_code` 只是蓝本，非可执行、非已验证；复用前核对许可证（LGPL/GPL/无 LICENSE 者只借鉴设计思想）与 commit/SHA-256，审阅后再改，不把蓝本代码直接嵌入公开仓库。

## 4. 原创架构探索

- 新假设按可证伪四元组写：前提 / 预期效应 / 验证器 / 反例条件；落 `HYPOTHESIS`，不晋升。
- 候选 Skill（`evaluator-first-discovery`、`falsification-gated-memory`）仍 CANDIDATE，过证伪门禁 + 人工审批才晋升。
- 对照实验复用成熟工具（如 OpenEvolve），不自研进化框架；预算、seed、评估器口径写进证据。
- 原创架构先写清新增机制与可证伪预测，再以小预算对照既有强基线；不要重复 FORK-04 已做的 E1，新实验必须有新的可证伪问题。

## 5. 科研结果反馈

- 真实结果写入私有 `fork04/ledger/` 风格账本：条目 + 类型化边 + 证据 + 状态演化 + 原生观察映射。
- 用 `ingest_native.py` 把结论写回 EvoScientist 原生观察（幂等）；假设不因单项实验自动晋级。
- 冻结层不覆写：FORK-02 指纹 `7f0301ea…cd90`、FORK-03 指纹 `03d69a98…ca010c` 保持不变。

## 6. 各宿主调用状态（FORK-05 实测）

| 宿主 | 状态 | 怎么用 |
|---|---|---|
| WorkBuddy（本会话） | TESTED | Skill 已装入 `~/.workbuddy/skills/`；重启会话后自动发现；直接 `bash .../retrieve.sh` |
| Antigravity | TESTED | Skill 已装入 `~/.gemini/config/skills/`；`agy -p` 实测发现并检索；需把 `rtk` 所在目录加入 PATH |
| Codex CLI | PARTIAL | Skill 已装入 `~/.codex/skills/`；真实调用发现 Skill，但命令执行被本机 exec helper 错误(1223)阻断 |
| EvoScientist | PARTIAL | 原生观察写入/检索可用；无模型后端，未跑真实 agent 轮次 |
| Gemini CLI | NOT_INSTALLED | 本机无 `gemini` 可执行文件；`.gemini` 属于 Antigravity |
| ChatGPT / Gemini Web | EXPORT_ONLY | 用 `bash $PD_RW_KNOWLEDGE_DIR/tools/export.sh --query "..." --out packet.md`，把小包粘贴进网页；不给整库 |

网页端导出示例（默认 public、带状态语义、无本地路径；私有需 `--scope all` 且仅本会话）：
```bash
bash "$PD_RW_KNOWLEDGE_DIR/tools/export.sh" --query "评估器 共演化" --limit 4 --out ./packet.md
bash "$PD_RW_KNOWLEDGE_DIR/tools/export.sh" --id F3-T05 --related --out ./packet.md
```

## 7. 边界（强制）

- 上游 `EvoScientist/` 源码零改动；不重复实验、不重新开发框架、不改其他科研项目。
- 私有账本、原始日志、实验代码、**任何私有路径**不得进入公开仓库或外发。
- 不把 CANDIDATE/HYPOTHESIS 表述为结论；不把 `reference_code` 说成可执行。
- 不擅自付费、不下载模型、不提取凭据；遇 429 立即停止。
- EvoScientist 官方认证方式：API key、`custom-openai`/`custom-anthropic` 端点、Claude Pro/Max OAuth（ccproxy）、ChatGPT Plus/Pro OAuth（`EvoSci login chatgpt`）。本隔离环境无 token/端点，未做真实模型调用——这是当前**保留的限制**，不是配置失败。
