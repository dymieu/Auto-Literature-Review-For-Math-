# Literature Review Task Definitions — lite（共 8 个任务）

`lite` 模式优先速度，最多调研 10 篇论文、不做任何 validator，最终只输出中文 PDF。

---

## 快速检索阶段

### T001: 一轮快速搜索候选论文
- **描述**: 读取 `idea.md`，提炼 1 个主问题和最多 2 个辅助关键词，调用 `arxiv_search` 搜索候选论文。整个任务中调用搜索程序**最多 5 次**；一旦达到 5 次，无论结果是否完美，都必须停止继续检索，并基于现有结果完成阶段总结。将 12-15 篇候选论文写入 `data/literature_db.json`，保留标准元数据字段，并补充 `keywords`、`relevance_score`（0-10）、`selection_reason`、`source_type: lite_search`。优先覆盖主题最相关、综述可用性高的论文。
- **优先级**: high
- **读取**: [idea.md]
- **写入**: [data/literature_db.json]
- **依赖**: []

### T002: 排序、下载并预提取 10 篇论文
- **描述**: 读取 `data/literature_db.json`，去重、补齐必要元数据，按 `relevance_score` 降序排序，保留最值得进入 lite 综述的前 10 篇论文，为保留论文写回连续 `rank: 1..10`，并记录简短入选理由。随后立即下载这 10 篇论文 PDF，固定保存为 `notes/papers/001.pdf` 至 `notes/papers/010.pdf`，同步回填 `pdf_local_path`。最后对这 10 篇执行文本预提取，生成对应 `*_extracted.md`，并把成功数量、失败数量、失败文件和回退策略记录到 `data/pdf_extract_manifest.json`。如个别提取失败，可在后续阅读时回退到 PDF；若重试本任务，优先复用已有 PDF 和已成功的提取结果，只补缺失部分。
- **优先级**: high
- **读取**: [data/literature_db.json]
- **写入**: [data/literature_db.json, notes/papers/*.pdf, notes/papers/*_extracted.md, data/pdf_extract_manifest.json]
- **依赖**: ["T001"]

---

## 快速阅读阶段

### T003: 批量快读论文 1-5
- **描述**: 优先读取 `notes/papers/001_extracted.md` 至 `notes/papers/005_extracted.md`，如提取失败则回退到对应 PDF。对每篇论文至少提取：研究问题、核心方法（不能只写方法名，需用 2-3 句说明机制）、关键数学原理/工具（若无明显数学推导，明确写“无明显数学推导”）、是否适合作为主线文献、关键局限、可引用的代表性结论。每篇论文必须单独成小节，不能只压成一小段话；建议每篇至少写出 6 个字段和约 180-300 字中文摘要。
- **优先级**: high
- **读取**: [notes/papers/001_extracted.md, notes/papers/002_extracted.md, notes/papers/003_extracted.md, notes/papers/004_extracted.md, notes/papers/005_extracted.md, notes/papers/001.pdf, notes/papers/002.pdf, notes/papers/003.pdf, notes/papers/004.pdf, notes/papers/005.pdf]
- **写入**: [notes/batch_01_05.md]
- **依赖**: ["T002"]

### T004: 批量快读论文 6-10
- **描述**: 按与 T003 相同的标准快读论文 6-10，输出 `notes/batch_06_10.md`。对每篇论文同样至少写出研究问题、核心方法机制、关键数学原理/工具（若无则明确说明）、关键局限和代表性结论；不能只写一小段话。额外标记与前 5 篇在方法、假设、数学处理或实验设置上的显著异同，为后续综述聚类做准备。建议每篇至少写出 6 个字段和约 180-300 字中文摘要。
- **优先级**: high
- **读取**: [notes/papers/006_extracted.md, notes/papers/007_extracted.md, notes/papers/008_extracted.md, notes/papers/009_extracted.md, notes/papers/010_extracted.md, notes/papers/006.pdf, notes/papers/007.pdf, notes/papers/008.pdf, notes/papers/009.pdf, notes/papers/010.pdf]
- **写入**: [notes/batch_06_10.md]
- **依赖**: ["T002"]

---

## 快速成稿阶段

### T005: 生成综述提纲与参考文献表
- **描述**: 读取 `data/literature_db.json`、`notes/batch_01_05.md`、`notes/batch_06_10.md`，完成两件事：（1）为 10 篇保留论文生成稳定 `citation_key`，写回 `data/literature_db.json`，并输出 `notes/references.md`；（2）输出 `notes/review_outline.md`，包含摘要主旨、3-4 个主题章节、每个章节拟覆盖的论文，以及最关键的 research gap。lite 模式优先形成可用框架，不追求长篇分析。
- **优先级**: high
- **读取**: [data/literature_db.json, notes/batch_01_05.md, notes/batch_06_10.md]
- **写入**: [data/literature_db.json, notes/references.md, notes/review_outline.md]
- **依赖**: ["T003", "T004"]

### T006: 撰写中文 Markdown 综述
- **描述**: 读取 `notes/review_outline.md`、两份 batch 笔记与 `notes/references.md`，写成中文综述 `literature_review.md`。必须按主题组织而非逐篇罗列，正文控制在 3-4 个主体章节内。优先采用“先快速搭骨架、后补关键分析”的方式推进：先写出摘要、引言和各主题章节的核心段落，再补过渡与局限性讨论。**分块写入**：每次只写一个段落组、一个 `###` 子节或不超过 `1500` 个中文字符；写完立即落盘。全文完成后，再通读一遍，修补段落过渡、术语不一致和重复表述，但仍按小块回写，不要整篇重写。
- **优先级**: high
- **读取**: [notes/review_outline.md, notes/batch_01_05.md, notes/batch_06_10.md, notes/references.md]
- **写入**: [literature_review.md]
- **依赖**: ["T005"]

### T007: 生成中文 LaTeX、参考文献并编译初版 PDF
- **描述**: 读取 `literature_review.md`、`notes/references.md` 与 `data/literature_db.json`，先将综述忠实转换为中文 LaTeX，生成 `literature_review_cn.tex`，并把参考文献整理为 `references.bib`。随后完成一次必要的引用核对并直接编译出初版 `literature_review_cn.pdf`。转换与修补时仍应分块处理：每次修改不超过一个局部段组、一个小节或 `60` 行左右的 LaTeX/BibTeX。若编译失败，优先修复最小范围的问题并重试，直到得到非空 PDF。
- **优先级**: high
- **读取**: [literature_review.md, notes/references.md, data/literature_db.json]
- **写入**: [literature_review_cn.tex, references.bib, literature_review_cn.pdf]
- **依赖**: ["T006"]

### T008: 润色中文 LaTeX 并重新编译 PDF
- **描述**: 读取 `literature_review_cn.tex`、`references.bib`、`literature_review.md` 与 `data/literature_db.json`，对中文 LaTeX 进行一次集中润色与排版修补。重点检查：学术表达是否顺畅、段落与小节衔接是否自然、LaTeX 环境是否规范、引用与 BibTeX 是否一致、编译是否稳定。必要时可对 `references.bib` 做最小修补，但不要重命名既有 `citation_key`。修改时继续按局部块进行，不要整篇重写；完成后重新编译并输出最终 `literature_review_cn.pdf`。
- **优先级**: high
- **读取**: [literature_review_cn.tex, references.bib, literature_review.md, data/literature_db.json]
- **写入**: [literature_review_cn.tex, references.bib, literature_review_cn.pdf]
- **依赖**: ["T007"]
