# 任务执行指令

## 当前任务

- **任务ID**: `T016`
- **描述**: 读取 `literature_review_cn.tex`、`references.bib`、`literature_review.md` 与 `data/literature_db.json`，对中文 LaTeX 进行集中润色与排版修补。重点检查：主题组织是否清晰、学术表达是否顺畅、章节层级与环境是否规范、引用与 BibTeX 是否一致、PDF 编译是否稳定。必要时可对 `references.bib` 做最小修补，但不要重命名既有 `citation_key`。修改时继续按小块回写，不要整篇重写；完成后重新编译并输出最终 `literature_review_cn.pdf`。
- **优先级**: high
- **输入**: ['literature_review_cn.tex', 'references.bib', 'literature_review.md', 'data/literature_db.json']
- **输出**: ['literature_review_cn.tex', 'references.bib', 'literature_review_cn.pdf']

## 本任务必需补充规则

## 运行底线

- 默认以 `{project_dir}` 为工作目录；只有任务明确要求时才改用 `{repo_root}` 或绝对路径
- 只处理当前任务，不要顺手推进其他 task
- 不要修改 `research_tasks.json`
- 已有产物优先增量修复，不要无理由整体重写
- 完成后必须写入 `history/{task_id}_iteration_1.md`
- 写 JSON 时使用 UTF-8 和 `ensure_ascii=False`

## 当前模式：pro

- 目标是在有限时间内兼顾结构质量与论证密度。
- 允许比 lite 更充分的阅读与归纳，但仍以 20 篇文献为硬边界。
- 不做语义 validator；当前任务需自行完成一次局部一致性检查。
- 优先保留对综述结构最有贡献的材料，不追求把所有细节都写满。

## 中文 LaTeX 润色焦点

- 只润色表达、标点、段落组织和 LaTeX 书写规范
- 不新增引用、不改写核心论证
- 保持数学公式与中文版综述完全一致
- 目标不是“基本可读”，而是通过严格质量复核；若未达到高质量学术表达水准，应主动继续打磨

## 引用校对要求

- 正文中每个 `\cite{key}` 都必须在 `references.bib` 中存在
- `references.bib` 中每个条目都应被正文引用，除非任务描述明确允许保留未用条目
- arXiv 链接与 `data/literature_db.json` 保持一致
- 发现问题优先最小修复，不要无理由批量改 key

## PDF 编译要求

- 中文稿使用时，按 `xelatex -> bibtex -> xelatex -> xelatex`
- 英文稿使用时，按 `pdflatex -> bibtex -> pdflatex -> pdflatex`
- 如果编译失败，先定位日志中的真实错误，再做最小修复
- 不要因为编译报错就擅自重写大段正文

## 大文件分段读写约束

- 不要一次性把全部输入载入上下文
- 按任务描述分 section / 分批次读取，读完一批就落盘
- 如果目标文件已存在，优先在现有内容上增量修改
- 不要为了润色方便而整体重写整篇长文

## 收尾一致性检查

- 全部分块写完后，必须再通读一次最终文件
- 通读时重点检查：
  - 相邻段落或相邻章节之间的过渡是否自然
  - 前后术语、记号、章节标题风格是否一致
  - 是否存在重复表述、冲突判断或前后不一致的语气
  - 如果是 LaTeX，检查新增块之间是否破坏环境闭合、引用风格或章节层级
- 收尾修改也要分块进行；若需要修补，仍遵守单次写入上限，不要整篇重写

## history 最小格式

`history/T016_iteration_1.md` 保持简短，至少包含：

```markdown
# T016 执行记录

## 任务信息
- 任务ID: T016
- 执行时间: [日期时间]

## 关键步骤
- [步骤]

## 产出文件
- [文件]: [状态]

## 问题和处理
- [无 / 问题及处理]

## 完成状态
[完成 / 部分完成]
```

只执行当前任务，不要额外确认。完成时输出 `<promise>TASK_COMPLETE</promise>`。
