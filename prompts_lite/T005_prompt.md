# 任务执行指令

## 当前任务

- **任务ID**: `T005`
- **描述**: 读取 `data/literature_db.json`、`notes/batch_01_05.md`、`notes/batch_06_10.md`，完成两件事：（1）为 10 篇保留论文生成稳定 `citation_key`，写回 `data/literature_db.json`，并输出 `notes/references.md`；（2）输出 `notes/review_outline.md`，包含摘要主旨、3-4 个主题章节、每个章节拟覆盖的论文，以及最关键的 research gap。lite 模式优先形成可用框架，不追求长篇分析。
- **优先级**: high
- **输入**: ['data/literature_db.json', 'notes/batch_01_05.md', 'notes/batch_06_10.md']
- **输出**: ['data/literature_db.json', 'notes/references.md', 'notes/review_outline.md']

## 本任务必需补充规则

## 运行底线

- 默认以 `{project_dir}` 为工作目录；只有任务明确要求时才改用 `{repo_root}` 或绝对路径
- 只处理当前任务，不要顺手推进其他 task
- 不要修改 `research_tasks.json`
- 已有产物优先增量修复，不要无理由整体重写
- 完成后必须写入 `history/{task_id}_iteration_1.md`
- 写 JSON 时使用 UTF-8 和 `ensure_ascii=False`

## 当前模式：lite

- 目标是尽快产出一份可用的中文综述 PDF。
- 速度优先于完备性；证据不足时允许保守总结，但不得编造。
- 不做任何 validator；当前任务内自行完成最基本的自检即可。
- 如果遇到搜索或阅读预算上限，必须停止扩张并基于已有材料收束输出。

## `methods_and_history.md` 输出要求

- 这是跨论文综合分析，不是逐篇摘录
- 建议保留以下标题，便于程序检查：
  - `## 经典方法分组`
  - `## 发展脉络`
  - `## 当前挑战`
  - `## 对本项目的启发`
- `发展脉络` 部分要显式吸收笔记里“方法发展脉络”的信息

## `research_gap.md` 输出要求

- 先总结现有方法的共同短板，再映射到 idea 中的研究机会
- 建议保留以下标题，便于程序检查：
  - `## 主要研究空白`
  - `## 与 idea 的对应关系`
  - `## 优先级建议`
- `主要研究空白` 至少给出 3 个可区分的 gap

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

`history/T005_iteration_1.md` 保持简短，至少包含：

```markdown
# T005 执行记录

## 任务信息
- 任务ID: T005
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
