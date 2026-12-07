# 跨 Agent 知识调用简明指南（FORK-04）

## 一句话

**先问清单，再按需检索，按资产类别使用；未测试的宿主不要说兼容。**

## 最小命令

```bash
# 环境：PD_RW_KNOWLEDGE_DIR=<私有库目录>
python knowledge/tools/reuse.py --manifest --host workbuddy
python knowledge/tools/reuse.py --query "<主题>" --limit 4 --json
python knowledge/tools/reuse.py --id <ID> --related --scope all --json
```

`reuse.py` 复用 EvoScientist 上游的 `search_documents`（ASCII 词 + CJK 二元切分 + IDF），只输出命中片段、状态、证据等级、来源、类型化边与状态演化。默认 `--scope public`；私有读取需显式 `--scope all`。

## 资产类别

| 类别 | 含义 | 可以怎么用 |
|---|---|---|
| `reference_knowledge` | 理论、机制、原则 | 作为推理与假设来源 |
| `reference_code` | 源码蓝本 | 读设计、查许可证，不声称可执行 |
| `executable_code` | 显式标记且已验证的代码 | 才能运行 |
| `verified_experience` | 有固定评估器与原始日志的结果 | 引用数值时必须带适用条件 |
| `innovation_hypothesis` | HYPOTHESIS / UNVERIFIED / CANDIDATE | 只能作为待验证候选 |

## 宿主状态（FORK-05 实测，非推断）

| 宿主 | 状态 | 依据 |
|---|---|---|
| WorkBuddy | **TESTED** | 本环境实跑检索并完成 E1 设计/解释；FORK-05 用共享启动器跑通 `--manifest` 与 `--id --related` 科研调用 |
| Antigravity | **TESTED** | `agy` 1.5.20 真实 print 调用发现并读取 Skill、运行共享启动器得到 records=556（该次把 rtk 目录临时加入 PATH） |
| Codex CLI | **PARTIAL** | `codex` 0.162.1 真实模型调用发现 Skill 位于 `~/.codex/skills/...`，但本机 exec helper 报 ShellExecuteExW 1223，命令未执行成功 |
| EvoScientist | **PARTIAL** | 原生观察写入 + 上游词法检索命中；无 LLM 后端，未跑真实 agent 轮次 |
| Gemini CLI | **NOT_INSTALLED** | 本机无 `gemini` 可执行文件；`~/.gemini` 属于 Antigravity |
| ChatGPT / Gemini Web | **EXPORT_ONLY** | 网页端不能读本地文件；用 `export.sh` 导出任务小包手动粘贴，不给整库 |

## 安装/移植（FORK-05：单库 + 共享启动器）

- 三台已装宿主共用**同一私有库**（`PD_RW_KNOWLEDGE_DIR`），只装薄 Skill 指针，不复制知识：
  - WorkBuddy：`~/.workbuddy/skills/cross-agent-knowledge-reuse/`
  - Codex：`~/.codex/skills/cross-agent-knowledge-reuse/`
  - Antigravity：`~/.gemini/config/skills/cross-agent-knowledge-reuse/`
- 所有检索统一走私有库自带启动器（避开系统 Python 缺依赖与相对路径漂移）：
  - `retrieve.sh`（Bash）/ `retrieve.ps1`（PowerShell）/ `export.sh`（网页端导出）。
  - 可用 `PD_RW_PYTHON` 覆盖解释器；启动器自动设置 `PD_RW_KNOWLEDGE_DIR`。
- EvoScientist：`/install-skill <本地路径>` 或 `skill_manager(action="install", source=...)`。
- 其他宿主：复制 `SKILL.md` + 本指南；**先自检并如实标记状态**，不要照抄 TESTED。

## 反面规则

- 不整库读取；不把私有 locator / `CASE-*` / 原始证据外发。
- 不把候选或假设写成结论；不把蓝本写成已验证代码。
- 不把未测试的宿主写成已兼容。
