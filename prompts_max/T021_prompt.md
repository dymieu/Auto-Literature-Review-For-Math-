# 任务执行指令

## 当前任务

- **任务ID**: `T021`
- **描述**: 读取 idea 文件以及所有名称带数字的阅读笔记（notes/*.md），分析现有研究的局限性和研究空白（Research Gap），以及 idea 中的想法可以解决哪些 gap，将分析结果保存为 notes/research_gap.md
- **优先级**: high
- **输入**: ['idea.md', 'notes/001.md', 'notes/002.md', 'notes/003.md', 'notes/004.md', 'notes/005.md', 'notes/006.md', 'notes/007.md', 'notes/008.md', 'notes/009.md', 'notes/010.md', 'notes/batch_11_14.md', 'notes/batch_15_18.md', 'notes/batch_19_22.md', 'notes/batch_23_26.md', 'notes/batch_27_30.md']
- **输出**: ['notes/research_gap.md']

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

## `research_gap.md` 输出要求

- 先总结现有方法的共同短板，再映射到 idea 中的研究机会
- 建议保留以下标题，便于程序检查：
  - `## 主要研究空白`
  - `## 与 idea 的对应关系`
  - `## 优先级建议`
- `主要研究空白` 至少给出 3 个可区分的 gap

## history 最小格式

`history/T021_iteration_1.md` 保持简短，至少包含：

```markdown
# T021 执行记录

## 任务信息
- 任务ID: T021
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
