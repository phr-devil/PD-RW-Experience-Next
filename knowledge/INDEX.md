# 知识资产公开索引（聚合信息，无私有内容）

本文件只给出迁移后的**聚合统计**和**访问方式**，不包含条目正文、标题、证据文件、本地路径或未发表结果。权威数据在仓库外私有目录，由 `PD_RW_KNOWLEDGE_DIR` 指定。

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

## 4. 跨 Agent 使用

| Agent | 入口 |
|---|---|
| WorkBuddy / Codex / Gemini CLI / Antigravity / ChatGPT | 运行上述纯 Python 工具，或读取 `--json` 输出；只需本地私有目录读权限 |
| EvoScientist | 原生 `search_observations` / `read_memory` 检索 397 条观察；类型化关系仍走 JSONL |

## 5. 发布边界

本仓库只保留 schema、模板、工具、聚合统计与跨 Agent 技能说明。任何条目正文、原始证据、私有路径、case 或未验证假设都不得提交到公开仓库。
