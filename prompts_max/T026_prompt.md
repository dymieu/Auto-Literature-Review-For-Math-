# 任务执行指令

## 当前任务

- **任务ID**: `T026`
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
- **输入**: ['literature_review.md', 'notes/references.md', 'data/literature_db.json']
- **输出**: ['literature_review_cn.tex', 'references.bib']

## 本任务必需补充规则

## 运行底线

- 默认以 `{project_dir}` 为工作目录；只有任务明确要求时才改用 `{repo_root}` 或绝对路径
- 只处理当前任务，不要顺手推进其他 task
- 不要修改 `research_tasks.json`
- 已有产物优先增量修复，不要无理由整体重写
- 完成后必须写入 `history/{task_id}_iteration_1.md`
- 写 JSON 时使用 UTF-8 和 `ensure_ascii=False`

## 当前模式：max

- 目标是质量优先，允许流程较慢。
- 应充分利用当前任务允许的输入材料，避免仓促收束。
- 只有少数任务会触发语义 validator；通过前仍需先满足确定性检查。
- 对大篇幅写作和润色任务，继续坚持分块读写与收尾通读。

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

## 大文件分段读写约束

- 不要一次性把全部输入载入上下文
- 按任务描述分 section / 分批次读取，读完一批就落盘
- 如果目标文件已存在，优先在现有内容上增量修改
- 不要为了润色方便而整体重写整篇长文

## history 最小格式

`history/T026_iteration_1.md` 保持简短，至少包含：

```markdown
# T026 执行记录

## 任务信息
- 任务ID: T026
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
