# 任务执行指令

## 当前任务

- **任务ID**: `T002`
- **描述**: 读取 `data/literature_db.json`，去重、补齐元数据并排序，保留最适合形成中文综述的前 20 篇，为保留论文写回连续 `rank: 1..20`，并简要标记其在综述中的角色（主线 / 对比 / 背景补充）。随后下载这 20 篇 PDF，固定保存为 `notes/papers/001.pdf` 至 `notes/papers/020.pdf`，回填 `pdf_local_path`。最后生成对应 `*_extracted.md`，并记录 `data/pdf_extract_manifest.json`。重试时优先复用已有文件，只补缺失部分。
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

## 当前模式：pro

- 目标是在有限时间内兼顾结构质量与论证密度。
- 允许比 lite 更充分的阅读与归纳，但仍以 20 篇文献为硬边界。
- 不做语义 validator；当前任务需自行完成一次局部一致性检查。
- 优先保留对综述结构最有贡献的材料，不追求把所有细节都写满。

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
