# 任务执行指令

## 当前任务

- **任务ID**: `T022`
- **描述**: 读取 `data/literature_db.json`，提取所有论文的元数据，先为每篇保留论文生成稳定且可复现的 `citation_key`，并将该字段写回 `data/literature_db.json`；然后整理为中文参考文献列表（含作者、标题、年份、arXiv 链接、对应的 `citation_key`），保存为 `notes/references.md`。自本任务起，`citation_key` 视为后续 LaTeX / BibTeX 引用链路的规范主键，下游任务优先复用，不要重新设计命名规则。
- **优先级**: high
- **输入**: ['data/literature_db.json']
- **输出**: ['notes/references.md', 'data/literature_db.json']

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

## `literature_db.json` 规则

- 保留 `arxiv_search` 原始字段：`arxiv_id`、`arxiv_url`、`pdf_url`、`title`、`authors`、`abstract`、`categories`、`primary_category`、`published_date`、`updated_date`
- 只增量维护工作流字段：`keywords`、`relevance_score`、`source_type`、`rank`、`pdf_local_path`、`citation_key`
- `relevance_score` 统一用这个字段名，不要自造近义字段
- 记录去重时以 `arxiv_id` 为主键；更新时合并，不删除无关旧字段
- `pdf_local_path` 必须与当前模式下的固定编号 PDF 文件一一对应

## 引用键规则

- `citation_key` 一旦在当前运行中生成，就成为唯一规范主键；后续任务必须复用
- 不要重新设计另一套 key 命名
- `notes/references.md` 中每条参考文献都显式写出对应 `citation_key`
- `\cite{}`、`references.bib`、`notes/references.md`、`data/literature_db.json` 之间必须一一对应

## `references.md` 输出格式

- 使用中文整理参考文献列表
- 每条参考文献单独成条，并显式包含：
  - `citation_key`
  - 作者
  - 标题
  - 年份
  - arXiv 链接
- 建议使用如下格式，便于程序检查：
  `1. [citation_key] 作者. 标题. 年份. arXiv: 链接`

## history 最小格式

`history/T022_iteration_1.md` 保持简短，至少包含：

```markdown
# T022 执行记录

## 任务信息
- 任务ID: T022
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
