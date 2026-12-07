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

## 宿主状态（实测，非推断）

| 宿主 | 状态 | 依据 |
|---|---|---|
| WorkBuddy | **TESTED** | 本环境实际执行检索，并用检索结果完成 E1 实验设计与结果解释 |
| EvoScientist | **PARTIAL** | 原生观察写入 + 上游词法检索命中；无 LLM 后端，未跑真实 agent 轮次 |
| Codex / Gemini CLI / Antigravity / ChatGPT | **UNTESTED** | 纯文本格式可移植，但本环境未安装或未调用 |

## 安装/移植

- EvoScientist：`/install-skill <本地路径>` 或 `skill_manager(action="install", source=...)`。
- WorkBuddy：把 `SKILL.md` 放到 `~/.workbuddy/skills/cross-agent-knowledge-reuse/`。
- 其他宿主：复制 `SKILL.md` + 本指南；**先自检并如实标记状态**，不要照抄 TESTED。

## 反面规则

- 不整库读取；不把私有 locator / `CASE-*` / 原始证据外发。
- 不把候选或假设写成结论；不把蓝本写成已验证代码。
- 不把未测试的宿主写成已兼容。
