# Literature Review Task Definitions — pro（共 16 个任务）

`pro` 模式兼顾效率和质量，调研 20 篇论文、不做语义 validator，最终只输出中文 PDF。

---

## 检索阶段

### T001: 一轮检索 20 篇候选论文
- **描述**: 读取 `idea.md`，设计 1 个主查询和最多 3 个补充查询，调用 `arxiv_search` 搜索候选论文。整个任务中调用搜索程序**最多 8 次**；超出预算前必须优先完成“主题覆盖”和“代表性方法覆盖”，达到预算后立即停止扩搜并开始收束。把 24-28 篇候选论文写入 `data/literature_db.json`，保留标准元数据字段，并补充 `keywords`、`relevance_score`（0-10）、`selection_reason`、`source_type: pro_search`。
- **优先级**: high
- **读取**: [idea.md]
- **写入**: [data/literature_db.json]
- **依赖**: []

### T002: 排序、下载并预提取 20 篇论文
- **描述**: 读取 `data/literature_db.json`，去重、补齐元数据并排序，保留最适合形成中文综述的前 20 篇，为保留论文写回连续 `rank: 1..20`，并简要标记其在综述中的角色（主线 / 对比 / 背景补充）。随后下载这 20 篇 PDF，固定保存为 `notes/papers/001.pdf` 至 `notes/papers/020.pdf`，回填 `pdf_local_path`。最后生成对应 `*_extracted.md`，并记录 `data/pdf_extract_manifest.json`。重试时优先复用已有文件，只补缺失部分。
- **优先级**: high
- **读取**: [data/literature_db.json]
- **写入**: [data/literature_db.json, notes/papers/*.pdf, notes/papers/*_extracted.md, data/pdf_extract_manifest.json]
- **依赖**: ["T001"]

---

## 精读阶段（前 10 篇）

### T003: 精读论文 1-2
- **描述**: 精读论文 1-2，重点记录问题定义、方法机制、关键公式、实验设定、局限性、与主题的关系，输出 `notes/deep_01_02.md`，全文中文。
- **优先级**: high
- **读取**: [notes/papers/001_extracted.md, notes/papers/002_extracted.md, notes/papers/001.pdf, notes/papers/002.pdf]
- **写入**: [notes/deep_01_02.md]
- **依赖**: ["T002"]

### T004: 精读论文 3-4
- **描述**: 按 T004 标准精读论文 3-4，输出 `notes/deep_03_04.md`。
- **优先级**: high
- **读取**: [notes/papers/003_extracted.md, notes/papers/004_extracted.md, notes/papers/003.pdf, notes/papers/004.pdf]
- **写入**: [notes/deep_03_04.md]
- **依赖**: ["T002"]

### T005: 精读论文 5-6
- **描述**: 按 T004 标准精读论文 5-6，输出 `notes/deep_05_06.md`。
- **优先级**: high
- **读取**: [notes/papers/005_extracted.md, notes/papers/006_extracted.md, notes/papers/005.pdf, notes/papers/006.pdf]
- **写入**: [notes/deep_05_06.md]
- **依赖**: ["T002"]

### T006: 精读论文 7-8
- **描述**: 按 T004 标准精读论文 7-8，输出 `notes/deep_07_08.md`。
- **优先级**: high
- **读取**: [notes/papers/007_extracted.md, notes/papers/008_extracted.md, notes/papers/007.pdf, notes/papers/008.pdf]
- **写入**: [notes/deep_07_08.md]
- **依赖**: ["T002"]

### T007: 精读论文 9-10
- **描述**: 按 T004 标准精读论文 9-10，输出 `notes/deep_09_10.md`。
- **优先级**: high
- **读取**: [notes/papers/009_extracted.md, notes/papers/010_extracted.md, notes/papers/009.pdf, notes/papers/010.pdf]
- **写入**: [notes/deep_09_10.md]
- **依赖**: ["T002"]

---

## 泛读阶段（11-20）

### T008: 泛读论文 11-14
- **描述**: 快速泛读论文 11-14，输出 `notes/batch_11_14.md`。对每篇论文至少提取：研究问题、核心方法（不能只写术语，需简述机制）、关键数学原理/工具（若无则写“无明显数学推导”）、代表性结论、局限性，以及与前 10 篇的对照信息。每篇论文必须单独成节，不能只写一小段话。
- **优先级**: high
- **读取**: [notes/papers/011_extracted.md, notes/papers/012_extracted.md, notes/papers/013_extracted.md, notes/papers/014_extracted.md, notes/papers/011.pdf, notes/papers/012.pdf, notes/papers/013.pdf, notes/papers/014.pdf]
- **写入**: [notes/batch_11_14.md]
- **依赖**: ["T002"]

### T009: 泛读论文 15-17
- **描述**: 快速泛读论文 15-17，输出 `notes/batch_15_17.md`。对每篇论文至少提取：研究问题、核心方法机制、关键数学原理/工具（若无则明确说明）、代表性结论、局限性，以及是否能补足现有综述主题中的缺口。每篇论文必须单独成节，不能只写一小段话。
- **优先级**: high
- **读取**: [notes/papers/015_extracted.md, notes/papers/016_extracted.md, notes/papers/017_extracted.md, notes/papers/015.pdf, notes/papers/016.pdf, notes/papers/017.pdf]
- **写入**: [notes/batch_15_17.md]
- **依赖**: ["T002"]

### T010: 泛读论文 18-20
- **描述**: 快速泛读论文 18-20，输出 `notes/batch_18_20.md`。对每篇论文至少提取：研究问题、核心方法机制、关键数学原理/工具（若无则明确说明）、代表性结论、局限性，以及可作为对比或局限性讨论的材料。每篇论文必须单独成节，不能只写一小段话。
- **优先级**: high
- **读取**: [notes/papers/018_extracted.md, notes/papers/019_extracted.md, notes/papers/020_extracted.md, notes/papers/018.pdf, notes/papers/019.pdf, notes/papers/020.pdf]
- **写入**: [notes/batch_18_20.md]
- **依赖**: ["T002"]

---

## 分析与成稿阶段

### T011: 方法谱系分析
- **描述**: 读取全部精读与泛读笔记，输出 `notes/methods_and_history.md`。要求形成清晰的方法分组、发展脉络和主要分歧点，为后续中文综述提供结构骨架。
- **优先级**: high
- **读取**: [notes/deep_01_02.md, notes/deep_03_04.md, notes/deep_05_06.md, notes/deep_07_08.md, notes/deep_09_10.md, notes/batch_11_14.md, notes/batch_15_17.md, notes/batch_18_20.md]
- **写入**: [notes/methods_and_history.md]
- **依赖**: ["T003", "T004", "T005", "T006", "T007", "T008", "T009", "T010"]

### T012: Research Gap 分析
- **描述**: 读取 `idea.md` 与全部阅读笔记，输出 `notes/research_gap.md`。明确现有研究的不足、主流路线的盲点，以及 idea 最可能切入的位置。
- **优先级**: high
- **读取**: [idea.md, notes/deep_01_02.md, notes/deep_03_04.md, notes/deep_05_06.md, notes/deep_07_08.md, notes/deep_09_10.md, notes/batch_11_14.md, notes/batch_15_17.md, notes/batch_18_20.md]
- **写入**: [notes/research_gap.md]
- **依赖**: ["T003", "T004", "T005", "T006", "T007", "T008", "T009", "T010"]

### T013: 整理参考文献与综述提纲
- **描述**: 读取 `data/literature_db.json`、`notes/methods_and_history.md` 与 `notes/research_gap.md`，完成两件事：（1）生成稳定 `citation_key`，写回 `data/literature_db.json`，并输出 `notes/references.md`；（2）输出 `notes/review_outline.md`，将综述主体压缩为 4-5 个大类，每类列出主要论文和论证重点。
- **优先级**: high
- **读取**: [data/literature_db.json, notes/methods_and_history.md, notes/research_gap.md]
- **写入**: [data/literature_db.json, notes/references.md, notes/review_outline.md]
- **依赖**: ["T011", "T012"]

### T014: 撰写中文 Markdown 综述
- **描述**: 读取全部分析材料与参考文献，撰写 `literature_review.md`。要求按主题组织，避免逐篇流水账，正文主体控制在 4-5 个大类中。**分块写入**：每次写一个 `###` 子章节、一个段落组或不超过 `1500` 个中文字符；写完立刻落盘。全文完成后，再做一轮自检，专门修补过渡、术语不一致、重复结论和局部逻辑跳跃，但仍按小块回写。
- **优先级**: high
- **读取**: [notes/review_outline.md, notes/methods_and_history.md, notes/research_gap.md, notes/deep_01_02.md, notes/deep_03_04.md, notes/deep_05_06.md, notes/deep_07_08.md, notes/deep_09_10.md, notes/batch_11_14.md, notes/batch_15_17.md, notes/batch_18_20.md, notes/references.md]
- **写入**: [literature_review.md]
- **依赖**: ["T013"]

### T015: 生成中文 LaTeX、参考文献并编译初版 PDF
- **描述**: 读取 `literature_review.md`、`notes/references.md` 与 `data/literature_db.json`，先将综述转换为 `literature_review_cn.tex`，并同步生成 `references.bib`。随后完成一次引用核对并直接编译出初版 `literature_review_cn.pdf`。重点确保 `citation_key` 在正文、BibTeX 和 `data/literature_db.json` 中保持一致。转换和修补时不要整篇重写；每次修改控制在一个局部段组、一个小节或 `60` 行以内。
- **优先级**: high
- **读取**: [literature_review.md, notes/references.md, data/literature_db.json]
- **写入**: [literature_review_cn.tex, references.bib, literature_review_cn.pdf]
- **依赖**: ["T014"]

### T016: 润色中文 LaTeX 并重新编译 PDF
- **描述**: 读取 `literature_review_cn.tex`、`references.bib`、`literature_review.md` 与 `data/literature_db.json`，对中文 LaTeX 进行集中润色与排版修补。重点检查：主题组织是否清晰、学术表达是否顺畅、章节层级与环境是否规范、引用与 BibTeX 是否一致、PDF 编译是否稳定。必要时可对 `references.bib` 做最小修补，但不要重命名既有 `citation_key`。修改时继续按小块回写，不要整篇重写；完成后重新编译并输出最终 `literature_review_cn.pdf`。
- **优先级**: high
- **读取**: [literature_review_cn.tex, references.bib, literature_review.md, data/literature_db.json]
- **写入**: [literature_review_cn.tex, references.bib, literature_review_cn.pdf]
- **依赖**: ["T015"]
