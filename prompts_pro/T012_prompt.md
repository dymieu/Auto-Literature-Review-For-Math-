# 任务执行指令

## 当前任务

- **任务ID**: `T012`
- **描述**: 读取 `idea.md` 与全部阅读笔记，输出 `notes/research_gap.md`。明确现有研究的不足、主流路线的盲点，以及 idea 最可能切入的位置。
- **优先级**: high
- **输入**: ['idea.md', 'notes/deep_01_02.md', 'notes/deep_03_04.md', 'notes/deep_05_06.md', 'notes/deep_07_08.md', 'notes/deep_09_10.md', 'notes/batch_11_14.md', 'notes/batch_15_17.md', 'notes/batch_18_20.md']
- **输出**: ['notes/research_gap.md']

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

## `research_gap.md` 输出要求

- 先总结现有方法的共同短板，再映射到 idea 中的研究机会
- 建议保留以下标题，便于程序检查：
  - `## 主要研究空白`
  - `## 与 idea 的对应关系`
  - `## 优先级建议`
- `主要研究空白` 至少给出 3 个可区分的 gap

## history 最小格式

`history/T012_iteration_1.md` 保持简短，至少包含：

```markdown
# T012 执行记录

## 任务信息
- 任务ID: T012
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
