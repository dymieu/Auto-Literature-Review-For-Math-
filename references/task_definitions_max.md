# Literature Review Task Definitions (共 35 个任务条目)

所有任务定义，编排器按此文件顺序执行。

---

## 搜索阶段

### T001: 搜索理论相关论文
- **描述**: 读取 idea 文件，提取其中的数学理论问题，调用 `arxiv_search` skill 在 arXiv 搜索论文，获取最相关的前 20 篇，把它们记录在 `data/literature_db.json` 中（如果文件中已存在，则优先复用并更新记录，不要删除之前的记录，也不要重复写入同一篇论文）。保存时保留 `arxiv_search` skill 返回的标准元数据字段（如 `arxiv_id`, `arxiv_url`, `pdf_url`, `title`, `authors`, `abstract`, `categories`, `primary_category`, `published_date`, `updated_date`），并补充工作流增强字段：`keywords`、`relevance_score`（0-10）、`source_type: theory`。仔细确认 arXiv 链接正确无误。**调用间隔统一为 0.5 秒；如通过命令行脚本调用，显式设置 `--min-delay 0.5`。**
- **优先级**: high
- **读取**: [idea.md]
- **写入**: [data/literature_db.json]
- **依赖**: []

### T002: 搜索近期相关论文
- **描述**: 读取 idea 文件，调用 `arxiv_search` skill 在 arXiv 上搜索近两年的相关论文，获取最相关的前 20 篇，把它们记录在 `data/literature_db.json` 中（如果文件中已存在，则优先复用并更新记录，不要删除之前的记录，也不要重复写入同一篇论文）。保存时保留 `arxiv_search` skill 返回的标准元数据字段（如 `arxiv_id`, `arxiv_url`, `pdf_url`, `title`, `authors`, `abstract`, `categories`, `primary_category`, `published_date`, `updated_date`），并补充工作流增强字段：`keywords`、`relevance_score`（0-10）、`source_type: recent`。仔细确认 arXiv 链接正确无误。**调用间隔统一为 0.5 秒；如通过命令行脚本调用，显式设置 `--min-delay 0.5`。**
- **优先级**: high
- **读取**: [idea.md, data/literature_db.json]
- **写入**: [data/literature_db.json]
- **依赖**: ["T001"]

### T003: 去重排序
- **描述**: 整理 `data/literature_db.json` 中的论文，去重并按照 `relevance_score` 降序排序（理论论文相关度加上 2，如果一篇论文属于多个分类，则取最高相关度），确保每篇论文的元数据完整，保留前 30 篇。排序完成后，为保留的论文连续回填 `rank: 1..30`，并保持增强字段与原始元数据字段同时存在。
- **优先级**: high
- **读取**: [data/literature_db.json]
- **写入**: [data/literature_db.json]
- **依赖**: ["T001", "T002"]

### T004: 下载论文 PDF
- **描述**: 基于 `data/literature_db.json` 中 `rank` 为 1-30 的 arXiv 元数据，调用 `arxiv_search` skill 下载前 30 篇论文的 PDF，并按排名固定保存为 `001.pdf`, `002.pdf`, `003.pdf` ... `030.pdf`，文件统一放在 `notes/papers/` 目录。重试或恢复时先检查已存在的 `notes/papers/XXX.pdf`，大小大于 0 且与 `rank` 对应的文件不得重复下载。若 `arxiv_search` 的默认下载文件名不是该格式，则在本任务内完成重命名或等价整理步骤，使下游任务可直接读取固定编号文件。同步在 `data/literature_db.json` 中回填本地 PDF 路径信息 `pdf_local_path`，并确保它与 `rank` 和固定编号文件一一对应。**调用间隔统一为 0.5 秒；如通过命令行脚本调用，显式设置 `--min-delay 0.5`；如使用 `download.py`，额外设置 `--parallel 1`。**
- **优先级**: high
- **读取**: [data/literature_db.json]
- **写入**: [notes/papers/*.pdf, data/literature_db.json]
- **依赖**: ["T003"]

### T004b: PDF 文本预提取
- **描述**: 调用 `pdf_reader` skill，对 `notes/papers/` 目录下的所有 PDF 执行批量文本预提取。执行命令：`python "{pdf_reader_script}" --input notes/papers/ --output notes/papers/ --format md`，命令的工作目录应为 `{project_dir}`。这将为每个 `XXX.pdf` 生成 `XXX_extracted.md`。执行完成后，检查生成的文件数量，把成功数量、失败数量、失败文件列表和回退说明记录到 `data/pdf_extract_manifest.json`。如果失败率超过 1/3（即少于 20/30 成功），记录警告但不视为任务失败——下游阅读任务会回退到直接读取 PDF。重试时优先复用已有 `XXX_extracted.md`，只补充缺失或空文件。
- **优先级**: high
- **读取**: [notes/papers/*.pdf]
- **写入**: [notes/papers/*_extracted.md, data/pdf_extract_manifest.json]
- **依赖**: ["T004"]

---

## 精读阶段（论文 1-10）

本阶段仍必须严格串行：`T005` 完成并通过验证后，才能派发 `T006`，依此类推。不得为了加速而并行阅读多篇论文。

**特别注意**：精读时务必仔细阅读论文的 Introduction 和 Related Work 部分，提取方法发展脉络信息（问题起源、关键里程碑、当前挑战、本文定位），写入笔记的"方法发展脉络"段落。记录 Related Work 中引用的重要但不在我们论文列表中的工作。

**T005-T014 通用要求**：阅读第 N 篇论文，优先读取 `notes/papers/NNN_extracted.md`，如提取失败则回退到 `notes/papers/NNN.pdf`；重点记录核心问题、主要方法、数学内容、局限性、创新点、Introduction/Related Work 中的方法发展脉络和可扩展阅读线索；输出 `notes/NNN.md`，用中文撰写。

### T005: 研读第1篇论文
- **描述**: 按 T005-T014 通用要求研读第 1 篇论文，保存为 `notes/001.md`。
- **优先级**: high
- **读取**: [notes/papers/001_extracted.md, notes/papers/001.pdf]
- **写入**: [notes/001.md]
- **依赖**: ["T004b"]

### T006: 研读第2篇论文
- **描述**: 按 T005-T014 通用要求研读第 2 篇论文，保存为 `notes/002.md`。
- **优先级**: high
- **读取**: [notes/papers/002_extracted.md, notes/papers/002.pdf]
- **写入**: [notes/002.md]
- **依赖**: ["T004b"]

### T007: 研读第3篇论文
- **描述**: 按 T005-T014 通用要求研读第 3 篇论文，保存为 `notes/003.md`。
- **优先级**: high
- **读取**: [notes/papers/003_extracted.md, notes/papers/003.pdf]
- **写入**: [notes/003.md]
- **依赖**: ["T004b"]

### T008: 研读第4篇论文
- **描述**: 按 T005-T014 通用要求研读第 4 篇论文，保存为 `notes/004.md`。
- **优先级**: high
- **读取**: [notes/papers/004_extracted.md, notes/papers/004.pdf]
- **写入**: [notes/004.md]
- **依赖**: ["T004b"]

### T009: 研读第5篇论文
- **描述**: 按 T005-T014 通用要求研读第 5 篇论文，保存为 `notes/005.md`。
- **优先级**: high
- **读取**: [notes/papers/005_extracted.md, notes/papers/005.pdf]
- **写入**: [notes/005.md]
- **依赖**: ["T004b"]

### T010: 研读第6篇论文
- **描述**: 按 T005-T014 通用要求研读第 6 篇论文，保存为 `notes/006.md`。
- **优先级**: high
- **读取**: [notes/papers/006_extracted.md, notes/papers/006.pdf]
- **写入**: [notes/006.md]
- **依赖**: ["T004b"]

### T011: 研读第7篇论文
- **描述**: 按 T005-T014 通用要求研读第 7 篇论文，保存为 `notes/007.md`。
- **优先级**: high
- **读取**: [notes/papers/007_extracted.md, notes/papers/007.pdf]
- **写入**: [notes/007.md]
- **依赖**: ["T004b"]

### T012: 研读第8篇论文
- **描述**: 按 T005-T014 通用要求研读第 8 篇论文，保存为 `notes/008.md`。
- **优先级**: high
- **读取**: [notes/papers/008_extracted.md, notes/papers/008.pdf]
- **写入**: [notes/008.md]
- **依赖**: ["T004b"]

### T013: 研读第9篇论文
- **描述**: 按 T005-T014 通用要求研读第 9 篇论文，保存为 `notes/009.md`。
- **优先级**: high
- **读取**: [notes/papers/009_extracted.md, notes/papers/009.pdf]
- **写入**: [notes/009.md]
- **依赖**: ["T004b"]

### T014: 研读第10篇论文
- **描述**: 按 T005-T014 通用要求研读第 10 篇论文，保存为 `notes/010.md`。
- **优先级**: high
- **读取**: [notes/papers/010_extracted.md, notes/papers/010.pdf]
- **写入**: [notes/010.md]
- **依赖**: ["T004b"]

---

## 泛读阶段（论文 11-30，每次 4 篇）

本阶段仍必须严格串行：`T015` 完成并通过验证后，才能派发 `T016`，依此类推。不得并行派发多个批量泛读任务。

**注意**：泛读时同样需要关注 Introduction 和 Related Work 部分，提取方法发展脉络信息。

**T015-T019 通用要求**：按指定编号范围批量快速阅读论文，优先读取对应 `*_extracted.md`，如提取失败则回退到对应 PDF；对每篇论文至少提取核心问题、主要方法（不能只写术语，需简述机制）、关键数学工具/原理（若无则明确写“无明显数学推导”）、代表性结论、局限性、方法发展脉络和启发；每篇论文必须单独成节，不能只压成一小段话。整合写入对应 batch 笔记，用中文撰写。

### T015: 批量泛读论文 11-14
- **描述**: 按 T015-T019 通用要求泛读论文 11-14，保存为 `notes/batch_11_14.md`。
- **优先级**: high
- **读取**: [notes/papers/011_extracted.md, notes/papers/012_extracted.md, notes/papers/013_extracted.md, notes/papers/014_extracted.md, notes/papers/011.pdf, notes/papers/012.pdf, notes/papers/013.pdf, notes/papers/014.pdf]
- **写入**: [notes/batch_11_14.md]
- **依赖**: ["T004b"]

### T016: 批量泛读论文 15-18
- **描述**: 按 T015-T019 通用要求泛读论文 15-18，保存为 `notes/batch_15_18.md`。
- **优先级**: high
- **读取**: [notes/papers/015_extracted.md, notes/papers/016_extracted.md, notes/papers/017_extracted.md, notes/papers/018_extracted.md, notes/papers/015.pdf, notes/papers/016.pdf, notes/papers/017.pdf, notes/papers/018.pdf]
- **写入**: [notes/batch_15_18.md]
- **依赖**: ["T004b"]

### T017: 批量泛读论文 19-22
- **描述**: 按 T015-T019 通用要求泛读论文 19-22，保存为 `notes/batch_19_22.md`。
- **优先级**: high
- **读取**: [notes/papers/019_extracted.md, notes/papers/020_extracted.md, notes/papers/021_extracted.md, notes/papers/022_extracted.md, notes/papers/019.pdf, notes/papers/020.pdf, notes/papers/021.pdf, notes/papers/022.pdf]
- **写入**: [notes/batch_19_22.md]
- **依赖**: ["T004b"]

### T018: 批量泛读论文 23-26
- **描述**: 按 T015-T019 通用要求泛读论文 23-26，保存为 `notes/batch_23_26.md`。
- **优先级**: high
- **读取**: [notes/papers/023_extracted.md, notes/papers/024_extracted.md, notes/papers/025_extracted.md, notes/papers/026_extracted.md, notes/papers/023.pdf, notes/papers/024.pdf, notes/papers/025.pdf, notes/papers/026.pdf]
- **写入**: [notes/batch_23_26.md]
- **依赖**: ["T004b"]

### T019: 批量泛读论文 27-30
- **描述**: 按 T015-T019 通用要求泛读论文 27-30，保存为 `notes/batch_27_30.md`。
- **优先级**: high
- **读取**: [notes/papers/027_extracted.md, notes/papers/028_extracted.md, notes/papers/029_extracted.md, notes/papers/030_extracted.md, notes/papers/027.pdf, notes/papers/028.pdf, notes/papers/029.pdf, notes/papers/030.pdf]
- **写入**: [notes/batch_27_30.md]
- **依赖**: ["T004b"]

---

## 分析阶段

### T020: 方法和发展脉络分析
- **描述**: 读取所有阅读笔记（notes/*.md），分析识别研究领域的经典方法和发展脉络，将总结报告保存为 notes/methods_and_history.md。**特别注意**：综合所有笔记中"方法发展脉络"段落收集到的领域历史信息（来自各论文的 Introduction/Related Work），构建从领域起源到现状的完整发展图景。
- **优先级**: high
- **读取**: [notes/001.md, notes/002.md, notes/003.md, notes/004.md, notes/005.md, notes/006.md, notes/007.md, notes/008.md, notes/009.md, notes/010.md, notes/batch_11_14.md, notes/batch_15_18.md, notes/batch_19_22.md, notes/batch_23_26.md, notes/batch_27_30.md]
- **写入**: [notes/methods_and_history.md]
- **依赖**: ["T005", "T006", "T007", "T008", "T009", "T010", "T011", "T012", "T013", "T014", "T015", "T016", "T017", "T018", "T019"]

### T021: Research Gap 分析
- **描述**: 读取 idea 文件以及所有名称带数字的阅读笔记（notes/*.md），分析现有研究的局限性和研究空白（Research Gap），以及 idea 中的想法可以解决哪些 gap，将分析结果保存为 notes/research_gap.md
- **优先级**: high
- **读取**: [idea.md, notes/001.md, notes/002.md, notes/003.md, notes/004.md, notes/005.md, notes/006.md, notes/007.md, notes/008.md, notes/009.md, notes/010.md, notes/batch_11_14.md, notes/batch_15_18.md, notes/batch_19_22.md, notes/batch_23_26.md, notes/batch_27_30.md]
- **写入**: [notes/research_gap.md]
- **依赖**: ["T005", "T006", "T007", "T008", "T009", "T010", "T011", "T012", "T013", "T014", "T015", "T016", "T017", "T018", "T019"]

---

## 综述撰写阶段（分批写，全部用中文 Markdown）

### T022: 整理参考文献列表
- **描述**: 读取 `data/literature_db.json`，提取所有论文的元数据，先为每篇保留论文生成稳定且可复现的 `citation_key`，并将该字段写回 `data/literature_db.json`；然后整理为中文参考文献列表（含作者、标题、年份、arXiv 链接、对应的 `citation_key`），保存为 `notes/references.md`。自本任务起，`citation_key` 视为后续 LaTeX / BibTeX 引用链路的规范主键，下游任务优先复用，不要重新设计命名规则。
- **优先级**: high
- **读取**: [data/literature_db.json]
- **写入**: [notes/references.md, data/literature_db.json]
- **依赖**: ["T003"]

### T023a: 撰写文献综述第1部分（论文 1-10）
- **描述**: 读取论文 1-10 的阅读笔记（notes/001.md 至 notes/010.md），撰写第1部分文献综述（按主题组织，非按时间），用中文 Markdown 撰写，保存为 literature_review_part1.md（根目录）。引用格式用 `[作者, 年份]`。**重要归并要求**：综述必须将论文归入 4-6 个大类（而非 10+ 个小类），每个大类至少涉及 3 篇论文的综合讨论。理论相近的方法必须归入同一大类（例如最优传输和薛定谔桥都属"分布传输理论"，各种 GAN 变体都属"对抗训练方法"）。充分利用笔记中"方法发展脉络"的信息构建叙事。**分步写入**：不要一次性输出整个文件。先读取 2-3 个笔记，写完对应部分后继续读取下一批，分多次写入 literature_review_part1.md。
- **优先级**: high
- **读取**: [notes/001.md, notes/002.md, notes/003.md, notes/004.md, notes/005.md, notes/006.md, notes/007.md, notes/008.md, notes/009.md, notes/010.md]
- **写入**: [literature_review_part1.md]
- **依赖**: ["T005", "T006", "T007", "T008", "T009", "T010", "T011", "T012", "T013", "T014"]

### T023b: 撰写文献综述第2部分（论文 11-20）
- **描述**: 读取论文 11-20 的阅读笔记（notes/batch_11_14.md, notes/batch_15_18.md, notes/batch_19_22.md 中仅对应论文 19-20 的部分），撰写第2部分文献综述，用中文 Markdown 撰写，保存为 literature_review_part2.md（根目录）。与 part1 风格一致，**继续沿用 part1 确立的大类框架**（不要新建分类），在已有大类下补充新论文的讨论。充分利用笔记中"方法发展脉络"的信息。**分步写入**：逐个读取 batch 笔记文件，读完一个写完对应部分后再读下一个；读取 `notes/batch_19_22.md` 时只抽取论文 19-20，避免与 T023c 重复。分多次写入 literature_review_part2.md。
- **优先级**: high
- **读取**: [notes/batch_11_14.md, notes/batch_15_18.md, notes/batch_19_22.md]
- **写入**: [literature_review_part2.md]
- **依赖**: ["T015", "T016", "T017"]

### T023c: 撰写文献综述第3部分（论文 21-30）
- **描述**: 读取论文 21-30 的阅读笔记（notes/batch_19_22.md 中仅对应论文 21-22 的部分, notes/batch_23_26.md, notes/batch_27_30.md），撰写第3部分文献综述，用中文 Markdown 撰写，保存为 literature_review_part3.md（根目录）。与 part1, part2 风格一致，**继续沿用已确立的大类框架**。充分利用笔记中"方法发展脉络"的信息。**分步写入**：读取 `notes/batch_19_22.md` 时只抽取论文 21-22，随后逐个读取其余 batch 笔记，读完一个写完对应部分后再读下一个，分多次写入 literature_review_part3.md。
- **优先级**: high
- **读取**: [notes/batch_19_22.md, notes/batch_23_26.md, notes/batch_27_30.md]
- **写入**: [literature_review_part3.md]
- **依赖**: ["T017", "T018", "T019"]

### T023d: 合并文献综述
- **描述**: 将三个部分合并为完整文献综述。**必须分步执行，逐步读取和处理，避免一次性读取所有文件导致上下文溢出**。具体步骤如下：
  1. **先读取辅助文件**：读取 notes/methods_and_history.md 和 notes/research_gap.md，掌握领域发展脉络和研究空白，作为合并时的组织骨架
  2. **逐步合并**：创建 literature_review.md 骨架（标题、摘要、引言、5个大类章节标题、研究空白章节标题、参考文献章节标题）。然后**每次只读取一个 part 文件**（先 part1，再 part2，最后 part3），读取后立即将其内容整合写入 literature_review.md，写完后再读取下一个 part。禁止一次性读取所有 part 文件
  3. **单次写入上限**：每次向 `literature_review.md` 新增或覆盖写入时，控制在一个自然段落组、一个 `###` 子章节或 `1200-1800` 个中文字符以内；写完立刻落盘，再继续下一块
  4. **整合处理**：每次整合一个 part 时，消除与已有内容的重复、添加过渡段落、确保逻辑连贯
  5. **归并检查**：所有 part 合并完成后，检查综述是否控制在 4-6 个大类，每个大类是否包含至少 3 篇论文的实质性讨论。如果某个大类论文不足，考虑将其合并到相近大类
  6. **收尾通读**：全文写完后，再通读一遍 `literature_review.md`，专门修补段落过渡、术语不一致、重复表述和局部逻辑跳跃；修补时继续按小块写入，不要整篇重写
  7. **读取约束说明**：下方 `读取` 中列出的 `literature_review_part1.md`、`literature_review_part2.md`、`literature_review_part3.md` 仅表示本任务涉及的输入资源，实际执行时必须按上述步骤顺序逐个读取，不得在任务开始时一次性全部加载
  覆盖保存为 literature_review.md（根目录）。
- **优先级**: high
- **读取**: [notes/methods_and_history.md, notes/research_gap.md, literature_review_part1.md, literature_review_part2.md, literature_review_part3.md, notes/references.md]
- **写入**: [literature_review.md]
- **依赖**: ["T020", "T021", "T022", "T023a", "T023b", "T023c"]

### T024: 综述质量审查与引用检查
- **描述**: 读取 literature_review.md 和 notes/references.md，执行以下质量审查并修改：
  1. **引用完整性**: 检查综述中所有 `[作者, 年份]` 引用是否都有对应的参考文献条目，补充缺失的引用和参考文献条目
  2. **流水账检测与改写**: 逐段检查，如果发现"论文A做了X，论文B做了Y，论文C做了Z"这种逐篇罗列式的流水账段落，必须改写为有综合分析的主题式论述
  3. **综合分析审查**: 检查每段论述是否包含跨论文的比较、对比和综合评价。每段主题论述应至少涉及2-3篇论文的关联讨论，而非单篇论文的孤立描述
  4. **分类归并审查**: 检查综述主体是否控制在 4-6 个大类，是否存在只有 1 篇论文的孤立小类。如果有，将小类合并到理论相近的大类中，确保每个大类有至少 3 篇论文的实质性讨论
  5. **论证链条审查**: 检查从背景介绍→方法分析→局限性讨论→研究空白的论证链条是否完整流畅
  6. **覆盖度检查**: 确保精读的10篇论文都在综述中被实质性讨论（非仅提及），泛读论文中高相关度的也应被引用
  修改后覆盖保存。**分步处理**：逐段读取 literature_review.md 进行审查修改，不要一次性载入全文再整体改写。
- **优先级**: high
- **读取**: [literature_review.md, notes/references.md]
- **写入**: [literature_review.md]
- **依赖**: ["T023d"]

### T024b: 数学记号一致性与严谨性审查
- **描述**: 读取 literature_review.md 及精读笔记（notes/001.md 至 notes/010.md），执行以下数学内容审查并修改：
  1. **记号一致性**: 检查全文数学符号是否统一（如噪声模型中 $x, y, n, \sigma$ 等符号含义全文一致，不同章节描述同一概念时使用相同记号）
  2. **记号定义清晰性**: 确保每个数学符号在首次出现时有明确定义（如"其中 $x$ 表示干净图像，$y$ 表示观测噪声图像"）
  3. **公式充实度**: 检查综述中关键方法的核心数学表达是否已呈现。对于涉及噪声模型（如泊松-高斯模型）、去噪公式（如 Tweedie 公式）、优化目标（如损失函数、ELBO）等核心理论的内容，必须有对应的数学公式支撑，而非仅用文字描述
  4. **跨论文公式统一化**: 不同论文可能使用不同符号体系描述相同或相近的数学对象。审查并统一这些记号（如在综述中统一用 $p(y|x)$ 表示似然，而非某处用 $p(y|x)$ 另一处用 $p_{Y|X}(y|x)$）
  5. **定理/命题精确性**: 如果综述中引用了定理、引理或命题（如 Tweedie 公式、SURE 估计器、后验矩递推等），确保其数学表述精确无误，与原论文笔记中的公式一致
  6. **数学推导逻辑**: 检查综述中出现的简短推导链条是否逻辑自洽，步骤之间是否有跳步或矛盾
  修改后覆盖保存。**分步处理**：分批读取精读笔记（每次 3-4 个），与 literature_review.md 对比检查时逐段进行，不要一次性载入所有笔记。
- **优先级**: high
- **读取**: [literature_review.md, notes/001.md, notes/002.md, notes/003.md, notes/004.md, notes/005.md, notes/006.md, notes/007.md, notes/008.md, notes/009.md, notes/010.md]
- **写入**: [literature_review.md]
- **依赖**: ["T024"]

## PDF 生成阶段

### T026: 生成中文 LaTeX 文件
- **描述**: 读取 `literature_review.md`，将其内容忠实转换为符合学术规范的中文 LaTeX 论文文件。使用 ctex 宏包支持中文排版，采用标准学术论文结构（标题、摘要、关键词、章节、参考文献）。同时将 `notes/references.md` 中的参考文献转换为 BibTeX 格式，生成 `references.bib`。必须优先复用 T022 已生成的 `citation_key`，确保 `\cite{}`、`references.bib`、`notes/references.md`、`data/literature_db.json` 中的 key 完全一致；不要在本任务中重新设计另一套 key 规则。

  **反幻觉强制要求（必须严格遵守）**：
  1. **忠实转换，禁止编造**：LaTeX 内容必须严格基于 `literature_review.md` 原文转换。不得添加原文中不存在的论点、数据、结论或参考文献
  2. **数学公式零幻觉**：所有数学公式必须来源于 `literature_review.md` 原文中的公式。不得凭记忆或推测编造任何数学表达式。如果原文中的公式表述不够精确，应保留原文的表述方式，而非"修正"为你认为正确的公式
  3. **引用零幻觉**：每个 `\cite{key}` 必须对应 `literature_review.md` 中实际存在的引用，且 key 必须来自 `notes/references.md` 中已有的 `citation_key`。不得创建原文中未提及的引用，不得发明新的 citation_key
  4. **数据零幻觉**：所有实验数据、数值结果、性能指标必须严格照搬原文。不得补充、推测或"修正"任何数值
  5. **结构忠实**：章节结构、段落划分、论证顺序应与原文一致。可以调整 LaTeX 排版格式，但不得重新组织论述逻辑或删增段落内容
  6. **存疑原则**：遇到原文表述模糊或不确定之处，宁可在 LaTeX 注释中标注 `% TODO: 核实`，也不要自行推断填充

  **分步写入**：分段读取 `literature_review.md` 并逐段转换为 LaTeX，分多次写入 `literature_review_cn.tex`。不要一次性读取全文再输出整个文件。
- **优先级**: high
- **读取**: [literature_review.md, notes/references.md, data/literature_db.json]
- **写入**: [literature_review_cn.tex, references.bib]
- **依赖**: ["T024b"]

### T027: 校对引用
- **描述**: 读取 `literature_review_cn.tex` 和 `references.bib`，执行全面引用校对：(1) 检查正文中每个 `\cite{key}` 在 `references.bib` 中都有对应条目；(2) 检查 `references.bib` 中每个条目都被正文引用；(3) 交叉核对 arXiv 链接与 `literature_db.json` 中的记录是否一致；(4) 检查 bibtex 条目格式是否规范（必填字段完整、作者格式正确、年份准确）；(5) 检查 `citation_key` 是否与 T022 / T026 建立的规范映射一致；(6) 修复发现的任何问题，但不要无理由整体重命名全部 key。**写入限制**：如果需要修改正文或 BibTeX，不要整份重写；每次只修一个引用簇、一个局部段组或不超过 `60` 行 LaTeX / 若干条 BibTeX 条目。全部修完后，通读一遍受影响章节，检查引用表述、局部衔接和 key 使用是否前后一致。修改后覆盖保存。
- **优先级**: high
- **读取**: [literature_review_cn.tex, references.bib, notes/references.md, data/literature_db.json]
- **写入**: [literature_review_cn.tex, references.bib]
- **依赖**: ["T026"]

### T028: 中文 LaTeX 润色
- **描述**: 读取 literature_review_cn.tex，以高质量中文学术论文标准进行润色：(1) 检查中文语言表达是否学术规范；(2) 检查 LaTeX 格式是否正确（公式编号、引用一致）；(3) 确保中文标点正确；(4) 术语前后一致；(5) 优化段落结构。修改后覆盖保存。
- **优先级**: high
- **读取**: [literature_review_cn.tex]
- **写入**: [literature_review_cn.tex]
- **依赖**: ["T027"]

### T029: 翻译为英文 LaTeX
- **描述**: 读取 literature_review_cn.tex，翻译为英文生成 literature_review_en.tex。**必须分段读取、逐段翻译、最后拼接，禁止一次性读取全部内容**。具体步骤：
  1. **第1步：读取 preamble（前30行左右）**，翻译文档头（移除 ctex，改用 `\documentclass[12pt,a4paper]{article}`，翻译标题/摘要/关键词），写入 literature_review_en.tex
  2. **第2步：逐 section 读取并翻译**。每次只读取一个 `\section` 的内容（约30-50行），翻译后追加到 literature_review_en.tex。用 `\input` 或直接追加均可，但最终必须是一个完整的 .tex 文件
  3. **单次写入上限**：每次新增写入控制在一个自然段组、一个 `\subsection{}` 局部块或 `60` 行以内；写完一块立即落盘，再继续下一块
  4. **第3步：读取参考文献部分**，翻译并追加
  5. **第4步：通读全文润色**，确保术语一致、过渡自然、bibtex key 与 references.bib 完全对应；如果发现衔接或译法不一致，按小块回写修补，不要整篇重写
  要求：(1) 保持 LaTeX 结构不变；(2) 英文学术写作规范；(3) 术语翻译准确一致；(4) bibtex key 保持一致；(5) 移除 ctex 设置

  **翻译忠实性**：严格基于 `literature_review_cn.tex` 翻译，不得添加、删除或修改原文内容。所有数学公式和引用必须与中文版一一对应。
- **优先级**: high
- **读取**: [literature_review_cn.tex]
- **写入**: [literature_review_en.tex]
- **依赖**: ["T028"]

### T030: 英文 LaTeX 润色
- **描述**: 读取 literature_review_en.tex，以英文母语级学术论文标准润色：(1) 语法和用词准确性；(2) 学术写作风格；(3) 术语一致性；(4) 引用风格规范；(5) 句式结构和连贯性。修改后覆盖保存。
- **优先级**: high
- **读取**: [literature_review_en.tex]
- **写入**: [literature_review_en.tex]
- **依赖**: ["T029"]

### T031: 编译中英文 PDF
- **描述**: 编译中英文两个 LaTeX 文件生成 PDF。(1) 中文版：xelatex → bibtex → xelatex ×2；(2) 英文版：pdflatex → bibtex → pdflatex ×2；(3) 验证 PDF 生成成功且内容完整；(4) 编译失败时分析日志修复问题。
- **优先级**: high
- **读取**: [literature_review_cn.tex, literature_review_en.tex, references.bib]
- **写入**: [literature_review_cn.pdf, literature_review_en.pdf]
- **依赖**: ["T028", "T030"]
