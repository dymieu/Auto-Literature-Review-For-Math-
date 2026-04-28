# 任务执行指令

## 当前任务

- **任务ID**: `T002`
- **描述**: 读取 `data/literature_db.json`，去重、补齐必要元数据，按 `relevance_score` 降序排序，保留最值得进入 lite 综述的前 10 篇论文，为保留论文写回连续 `rank: 1..10`，并记录简短入选理由。随后立即下载这 10 篇论文 PDF，固定保存为 `notes/papers/001.pdf` 至 `notes/papers/010.pdf`，同步回填 `pdf_local_path`。最后对这 10 篇执行文本预提取，生成对应 `*_extracted.md`，并把成功数量、失败数量、失败文件和回退策略记录到 `data/pdf_extract_manifest.json`。如个别提取失败，可在后续阅读时回退到 PDF；若重试本任务，优先复用已有 PDF 和已成功的提取结果，只补缺失部分。
- **优先级**: high
- **输入**: ['data/literature_db.json']
- **输出**: ['data/literature_db.json', 'notes/papers/*.pdf', 'notes/papers/*_extracted.md', 'data/pdf_extract_manifest.json']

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

## PDF 预提取要求

- 在 `{project_dir}` 下运行：
  `python "{pdf_reader_script}" --input notes/papers/ --output notes/papers/ --format md`
- 为每个 `XXX.pdf` 生成 `XXX_extracted.md`
- 生成 `data/pdf_extract_manifest.json`，至少记录：`success_count`、`failure_count`、`failed_files`、`fallback_strategy`
- 重试时优先复用已有且非空的 `*_extracted.md`，只补缺失或空文件
- 如果成功数明显偏低，先记录 warning 和回退策略；是否判定任务失败，以当前任务描述为准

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
