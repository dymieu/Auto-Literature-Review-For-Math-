# 任务执行指令

## 当前任务

- **任务ID**: `T001`
- **描述**: 读取 `idea.md`，提炼 1 个主问题和最多 2 个辅助关键词，调用 `arxiv_search` 搜索候选论文。整个任务中调用搜索程序**最多 5 次**；一旦达到 5 次，无论结果是否完美，都必须停止继续检索，并基于现有结果完成阶段总结。将 12-15 篇候选论文写入 `data/literature_db.json`，保留标准元数据字段，并补充 `keywords`、`relevance_score`（0-10）、`selection_reason`、`source_type: lite_search`。优先覆盖主题最相关、综述可用性高的论文。
- **优先级**: high
- **输入**: ['idea.md']
- **输出**: ['data/literature_db.json']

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

`history/T001_iteration_1.md` 保持简短，至少包含：

```markdown
# T001 执行记录

## 任务信息
- 任务ID: T001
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
