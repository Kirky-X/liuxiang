---
name: liuxiang
description: "学术研究：search（明确搜索、下载论文或核查引用时使用）、paper（12-agent 论文写作，11 模式，6 论文类型，5 引用格式，含综述章节）、reviewer（7-agent 多视角同行评审，6 模式）、pipeline（端到端 10 阶段流水线，含门禁与 Material Passport 续跑）。只提炼已有材料为笔记或产品选型报告→cangjie；只转换本地文档或修复格式→lizhu。无参、出现 DOI/arXiv 或文件名不触发联网。"
metadata:
  version: "0.1.10"
  author: "Kirky-X"
  repo: "https://github.com/Kirky-X/liuxiang"
  tags: "academic-research, paper-search, paper-download, paper-writing, peer-review, arxiv, semantic-scholar, pdf-to-markdown, literature-review, research-pipeline"
---

# 学术研究全流程套件

四个模块的统一入口，覆盖从文献检索到论文定稿的完整学术生命周期。

| 模块 | 功能 | 实现 | 流程文档 |
| ---- | ---- | ---- | -------- |
| **search** | 论文搜索与下载转 Markdown | 脚本驱动（Semantic Scholar / OpenAlex / arXiv / DBLP / Europe PMC / Crossref / PubMed / CORE / OpenAIRE 多源 + ChinaXiv 下载 + OpenCitations 引用图谱） | [`reference/search.md`](reference/search.md) |
| **paper** | 12-agent 论文写作（full/plan/outline-only/revision/revision-coach/abstract-only/lit-review/format-convert/citation-check/disclosure/rebuttal-audit） | 多 agent | [`reference/paper.md`](reference/paper.md) |
| **reviewer** | 7-agent 多视角同行评审（full/re-review/quick/methodology-focus/guided/calibration，full 可选检索增强） | 多 agent | [`reference/reviewer.md`](reference/reviewer.md) |
| **pipeline** | 端到端 10 阶段流水线编排（研究→写作→诚信审查→评审→修订→定稿，脚本化阶段门禁 + passport 续跑） | orchestrator 调度 paper/reviewer | [`reference/pipeline.md`](reference/pipeline.md) |

## 模块路由

先看最终交付物：撰写论文综述章节用 `paper lit-review`，审读论文给评审意见用 `reviewer`。已有材料的笔记、综述论文总结或产品选型报告归 `cangjie`；独立的 PDF 原样转 Markdown 归 `lizhu`。正在执行学术流程或明确点名本转换器时，本模块可直接使用 `pdf2md.py`，不重复转换。

无参数且上下文没有明确目标时只列模块；裸 DOI、arXiv 编号、文件名都不是检索指令。只说“做个文献综述”或“整理 PDF”且用途不明时，先区分交付物。限定“只用附件”时，写作和评审均不联网、不下载、不上传；证据不足标明限制。只有明确要求补查才向外部服务传送必要的公开检索词或标识符，不发送未公开稿件或凭证。

解析 `$ARGUMENTS[0]`：

- **`search`（或在有明确检索意图时省略模块）** → 读 [`reference/search.md`](reference/search.md)。只要求搜索时不自动下载全文。
- **未知显式模块名** → 提示有效名称，不把拼写错误当成检索请求。
- **`paper`** → 读 [`reference/paper.md`](reference/paper.md)，`$ARGUMENTS[1]` 作模式（默认 `full`），执行写作。
- **`reviewer`** → 读 [`reference/reviewer.md`](reference/reviewer.md)，`$ARGUMENTS[1]` 作模式（默认 `full`），执行评审。
- **`pipeline`（或 `full`）** → 读 [`reference/pipeline.md`](reference/pipeline.md)，执行 10 阶段流水线，orchestrator 在各阶段内部调度 paper/reviewer 模块。

各 `reference/<module>.md` 内对 `agents/`、`references/`、`examples/`、`templates/` 的引用在本技能根目录下解析，路径自洽。

### 模块协作链路

```
search (检索下载原始论文) → paper (写作) → integrity 审查 → reviewer (评审)
  → paper (修订) → reviewer (re-review) → 最终 integrity → 定稿
```

`pipeline` 模块编排上述全链路（10 阶段 + 强制诚信审查 + 两阶段评审）。

---

## search 模块速览（4 条核心命令）

脚本需要 Python 3.11+。机器上的 `python3` 若较旧，请选择已有的 3.11+ 解释器或使用隔离虚拟环境，不改系统 Python。

详细用法（数据源选择、标识符类型、备用转换器、已知局限、handoff 格式）**Read [`reference/search.md`](reference/search.md)**。

```bash
# 1. 搜索论文（多源聚合推荐）
python3 scripts/search_papers.py "<关键词或标题>" --source multi --limit 20 --json

# 2. 下载一篇论文并转成 Markdown（arXiv ID / DOI / S2 ID / ChinaXiv / PDF 链接均可）
python3 scripts/download_paper.py "2306.12345" -o paper.md

# 3. 学术流程内本地 PDF 转 Markdown，不从文件名推断 arXiv 编号
python3 scripts/pdf2md.py <pdf文件路径> -o output.md

# 4. 引用关系查询（citation-check / reviewer 证据核验）
python3 scripts/citation_graph.py "<DOI>" --direction citations
```

要点：只有开放获取论文能下载全文，拿不到全文时把搜索返回的摘要整理给用户，不要编造结果；搜索结果列表要清晰展示给用户，并提示可以说"下载第 N 篇"。质量门禁脚本（`check_pipeline_integrity.py` / `check_latex.py` / `passport_tool.py` / `check_inventory.py`）见 pipeline/paper 模块文档。

### 与其他模块的衔接

独立检索不自动进入下载、写作或评审。需交给 `cangjie` 时只传标题、已知来源、可用正文或产物路径、页码及缺失范围，区分题录、摘要、全文。

search 产物（Markdown 全文清单，每篇含标题/来源/本地路径）是 paper 模块 Phase 1 `literature_strategist_agent` 与 pipeline 模块 Stage 1 的输入语料，交接格式见 [`reference/search.md`](reference/search.md) §「与其他模块的衔接」。
