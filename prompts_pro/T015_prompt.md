# 任务执行指令

## 当前任务

- **任务ID**: `T015`
- **描述**: 读取 `literature_review.md`、`notes/references.md` 与 `data/literature_db.json`，先将综述转换为 `literature_review_cn.tex`，并同步生成 `references.bib`。随后完成一次引用核对并直接编译出初版 `literature_review_cn.pdf`。重点确保 `citation_key` 在正文、BibTeX 和 `data/literature_db.json` 中保持一致。转换和修补时不要整篇重写；每次修改控制在一个局部段组、一个小节或 `60` 行以内。
- **优先级**: high
- **输入**: ['literature_review.md', 'notes/references.md', 'data/literature_db.json']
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

## LaTeX 转写要求

- 严格忠实于 `literature_review.md`，不要补写原文没有的论点、数据、公式或引用
- 所有 `\cite{key}` 必须来自已有 `citation_key`
- 生成 `references.bib` 时复用现有 key，不要整体重命名
- 中文稿使用 `ctex` 相关设置；排版可调整，论证内容不要改写

## 引用键规则

- `citation_key` 一旦在当前运行中生成，就成为唯一规范主键；后续任务必须复用
- 不要重新设计另一套 key 命名
- `notes/references.md` 中每条参考文献都显式写出对应 `citation_key`
- `\cite{}`、`references.bib`、`notes/references.md`、`data/literature_db.json` 之间必须一一对应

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

## history 最小格式

`history/T015_iteration_1.md` 保持简短，至少包含：

```markdown
# T015 执行记录

## 任务信息
- 任务ID: T015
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
