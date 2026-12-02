# Contributing

[English](#english) · [简体中文](#chinese)

<a id="english"></a>
## English

The most useful contributions are a missing study, a corrected reference, a newer published version, or a clearer account of what a paper actually tested. An issue with a primary link and a short explanation is enough; you do not need to edit the data yourself.

### What belongs here

We include research on AI's effects on scientific practice, AI-based evaluation of scientific contributions, scientific agents and their evaluation, and methods or data useful for metascience. Selected foundations explain the field's questions and measures. General AI news, product announcements without research evidence, and unrelated domain models are outside the collection's scope.

### Adding or updating a paper

1. Check `data/papers.json` for the title, DOI and arXiv identifier. Prefer the verified published version of an existing study over adding its preprint again. Distinct follow-up studies may have their own entries.
2. Check a primary source: the publisher, proceedings, author-deposited manuscript or official report. Record the current title, year, venue and publication type. A submitted paper is not an accepted conference paper. If the journal issue year differs from its online publication date, record that in `verification_note`.
3. Add an original, concise description in `summary_en` and `summary_zh`. Describe the specific task, evidence or finding. Distinguish associations from causal estimates and proxy labels from expert judgments. Preserve substantive limitations that change how a result should be read.
4. Keep the title in its original language in both editions. Add code or data links only when their relationship to the study is confirmed by the primary source or author project.
5. Preserve the stable `id`, add the URLs consulted in `source_urls`, and record the check date in `verified_on`. The latter records a bibliographic/content check, not independent replication or full-text review.
6. Run the commands below and commit the data together with both generated README files.

```bash
python scripts/build_readme.py
python scripts/build_readme.py --check
```

The generator uses Python's standard library. It checks required fields, duplicate titles and identifiers, categories, URL syntax, internal anchors, relative file links, and agreement between the data and both README editions. It does not verify the claims made by a paper or perform live checks of every external URL.

`data/resources.json` contains the resource directory. Resource entries can accompany publications in the main list; they are counted separately. Changes to layout and section introductions go in `scripts/build_readme.py`.

### Search coverage of the initial collection

The initial search was completed on **2 December 2026**. It combined topic searches with follow-up searches for named works, authors, published versions and resources. Sources consulted included journal and publisher sites, arXiv, NBER, ACL Anthology, ICLR/ICML/NeurIPS proceedings, OpenReview, official institutional reports and author project repositories.

Searches covered:

- AI adoption, AI-assisted writing, research productivity, the organization of science, knowledge exploration, scientific diversity, inequality, publishing and research integrity.
- Research quality and REF-based assessment, novelty and originality, scientific impact, peer-review feedback, bias, prompt sensitivity, reliability and specialised evaluation datasets.
- Research agents, hypothesis generation and testing, literature synthesis, scientific reasoning, research replication and scientific-agent benchmarks.
- Scientific document embeddings, citation functions and claim relations, structured evidence extraction, scholarly graphs, and foundational work on research measurement.

The aim was broad coverage with traceable sources, not a formal systematic review with exhaustive database exports. Many entries were checked against primary abstracts and bibliographic records; key version changes, research designs and resource claims received additional checks in the available text. Access restrictions and other limitations are recorded in individual `verification_note` fields. No study was independently replicated for this catalogue.

### Corrections and contested evidence

Keep a correction or substantive methodological challenge visible when it affects the interpretation of an included result. For example, the collection links the 2025 Science study of LLMs and scientific production with the subsequent PNAS critique, and notes the statistical reanalysis of the JAMA affiliation-bias experiment. Do not present either side of a live dispute as settled simply because it appears in a prestigious venue.

The initial search excluded *Artificial Intelligence, Scientific Discovery, and Product Innovation* by Aidan Toner-Rodgers because [MIT publicly stated that it had no confidence in the data and requested withdrawal](https://economics.mit.edu/news/assuring-accurate-research-record). This exclusion is a decision about that specific evidence, not about the broader research question.

### Reuse

Link to and cite the original research. Papers, code and datasets retain their own terms; listing them here does not grant a licence to redistribute them. This repository does not host article PDFs or copy published abstracts.

<a id="chinese"></a>
## 简体中文

欢迎补充遗漏文献、修正书目信息、更新正式发表版本，或改进对研究内容的概括。提供原文链接和简短说明即可，不必亲自编辑数据文件。

### 如何更新

先在 `data/papers.json` 中检查题名、DOI 和 arXiv 编号。同一研究的预印本与正式版通常合并，不重复计数。以出版社、会议论文集、作者公开手稿或官方报告核实题名、年份、渠道和发表状态；不能把投稿或在审信息写成已接收。期刊卷期年份与在线发表年份不一致时，在备注中说明。

中英文各写一句简洁、独立撰写的简介，具体说明研究做了什么、采用了什么参照或发现了什么。相关性与因果效应、指标代理与专家判断需要区分。论文标题保留原文，代码和数据链接须能确认由原论文或作者项目提供。

保留条目的稳定 `id`，在 `source_urls` 中记录核查来源，在 `verified_on` 中记录核查日期。`verification_note` 应说明核查依据、版本关系和必要限制；核对摘要和书目信息不等同于完整精读或独立复现。

编辑后运行：

```bash
python scripts/build_readme.py
python scripts/build_readme.py --check
```

脚本只使用 Python 标准库，会检查必填信息、重复记录、分类、网址格式、目录锚点、相对路径，以及中英文页面与数据的一致性。它不负责验证论文结论，也不自动联网检查所有外部链接。资源目录在 `data/resources.json`；页面结构和栏目介绍在 `scripts/build_readme.py`。

### 首版检索与证据说明

首版检索完成于 **2026 年 12 月 2 日**，围绕 AI 对科学的影响、AI 科研评价、科研能力、科学文本方法与数据资源分别检索，并追踪代表性论文、发表版本和作者项目。检索使用了期刊和出版社页面、arXiv、NBER、ACL Anthology、主要机器学习会议论文集、OpenReview 及官方机构报告。

这是广泛检索形成的精选目录，并非经过全库导出与穷尽筛查的系统综述。多数条目核对了一手摘要和发表信息，涉及版本更名、重要研究设计及资源说明的条目进一步核对了可获得的正文。无法直接阅读全文等限制保留在逐条备注中。

对于会影响结论解释的方法学争议，应保留后续批评或更正。例如，LLM 与科研生产力的 Science 论文及后续 PNAS 批评一并列出，JAMA 机构偏见实验也注明了后续统计重分析。被机构公开质疑数据并要求撤下的研究不作为可靠实证纳入，具体情况见上方英文说明及原始公告。

使用这里的研究时请引用原论文。所链接论文、代码和数据各自适用原有条款；本仓库不转载论文 PDF 或已发表摘要。
