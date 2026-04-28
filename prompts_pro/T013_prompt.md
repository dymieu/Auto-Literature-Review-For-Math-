# 任务执行指令

## 当前任务

- **任务ID**: `T013`
- **描述**: 读取 `data/literature_db.json`、`notes/methods_and_history.md` 与 `notes/research_gap.md`，完成两件事：（1）生成稳定 `citation_key`，写回 `data/literature_db.json`，并输出 `notes/references.md`；（2）输出 `notes/review_outline.md`，将综述主体压缩为 4-5 个大类，每类列出主要论文和论证重点。
- **优先级**: high
- **输入**: ['data/literature_db.json', 'notes/methods_and_history.md', 'notes/research_gap.md']
- **输出**: ['data/literature_db.json', 'notes/references.md', 'notes/review_outline.md']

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

`history/T013_iteration_1.md` 保持简短，至少包含：

```markdown
# T013 执行记录

## 任务信息
- 任务ID: T013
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
