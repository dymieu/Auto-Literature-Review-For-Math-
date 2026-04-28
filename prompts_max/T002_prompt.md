# 任务执行指令

## 当前任务

- **任务ID**: `T002`
- **描述**: 读取 idea 文件，调用 `arxiv_search` skill 在 arXiv 上搜索近两年的相关论文，获取最相关的前 20 篇，把它们记录在 `data/literature_db.json` 中（如果文件中已存在，则优先复用并更新记录，不要删除之前的记录，也不要重复写入同一篇论文）。保存时保留 `arxiv_search` skill 返回的标准元数据字段（如 `arxiv_id`, `arxiv_url`, `pdf_url`, `title`, `authors`, `abstract`, `categories`, `primary_category`, `published_date`, `updated_date`），并补充工作流增强字段：`keywords`、`relevance_score`（0-10）、`source_type: recent`。仔细确认 arXiv 链接正确无误。**调用间隔统一为 0.5 秒；如通过命令行脚本调用，显式设置 `--min-delay 0.5`。**
- **优先级**: high
- **输入**: ['idea.md', 'data/literature_db.json']
- **输出**: ['data/literature_db.json']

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

## arXiv 检索/下载约束

- 检索、元数据获取、PDF 下载优先使用 `arxiv_search`
- 如果 `arxiv_search` 不可用，直接失败，不要编造论文或链接
- 多次调用之间统一等待 `0.5` 秒
- 如果走命令行脚本，显式设置 `--min-delay 0.5`
- 如果走 `download.py` 批量下载，额外设置 `--parallel 1`
- 发现超时或错误时，等待 `0.5` 秒再重试

## `literature_db.json` 规则

- 保留 `arxiv_search` 原始字段：`arxiv_id`、`arxiv_url`、`pdf_url`、`title`、`authors`、`abstract`、`categories`、`primary_category`、`published_date`、`updated_date`
- 只增量维护工作流字段：`keywords`、`relevance_score`、`source_type`、`rank`、`pdf_local_path`、`citation_key`
- `relevance_score` 统一用这个字段名，不要自造近义字段
- 记录去重时以 `arxiv_id` 为主键；更新时合并，不删除无关旧字段
- `pdf_local_path` 必须与当前模式下的固定编号 PDF 文件一一对应

## history 最小格式

`history/T002_iteration_1.md` 保持简短，至少包含：

```markdown
# T002 执行记录

## 任务信息
- 任务ID: T002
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
