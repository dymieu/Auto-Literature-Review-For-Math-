# 任务执行指令

## 当前任务

- **任务ID**: `T004b`
- **描述**: 调用 `pdf_reader` skill，对 `notes/papers/` 目录下的所有 PDF 执行批量文本预提取。执行命令：`python "{pdf_reader_script}" --input notes/papers/ --output notes/papers/ --format md`，命令的工作目录应为 `{project_dir}`。这将为每个 `XXX.pdf` 生成 `XXX_extracted.md`。执行完成后，检查生成的文件数量，把成功数量、失败数量、失败文件列表和回退说明记录到 `data/pdf_extract_manifest.json`。如果失败率超过 1/3（即少于 20/30 成功），记录警告但不视为任务失败——下游阅读任务会回退到直接读取 PDF。重试时优先复用已有 `XXX_extracted.md`，只补充缺失或空文件。
- **优先级**: high
- **输入**: ['notes/papers/*.pdf']
- **输出**: ['notes/papers/*_extracted.md', 'data/pdf_extract_manifest.json']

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

## PDF 预提取要求

- 在 `{project_dir}` 下运行：
  `python "{pdf_reader_script}" --input notes/papers/ --output notes/papers/ --format md`
- 为每个 `XXX.pdf` 生成 `XXX_extracted.md`
- 生成 `data/pdf_extract_manifest.json`，至少记录：`success_count`、`failure_count`、`failed_files`、`fallback_strategy`
- 重试时优先复用已有且非空的 `*_extracted.md`，只补缺失或空文件
- 如果成功数明显偏低，先记录 warning 和回退策略；是否判定任务失败，以当前任务描述为准

## history 最小格式

`history/T004b_iteration_1.md` 保持简短，至少包含：

```markdown
# T004b 执行记录

## 任务信息
- 任务ID: T004b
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
