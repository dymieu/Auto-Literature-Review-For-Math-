# 任务执行指令

## 当前任务

- **任务ID**: `T011`
- **描述**: 读取全部精读与泛读笔记，输出 `notes/methods_and_history.md`。要求形成清晰的方法分组、发展脉络和主要分歧点，为后续中文综述提供结构骨架。
- **优先级**: high
- **输入**: ['notes/deep_01_02.md', 'notes/deep_03_04.md', 'notes/deep_05_06.md', 'notes/deep_07_08.md', 'notes/deep_09_10.md', 'notes/batch_11_14.md', 'notes/batch_15_17.md', 'notes/batch_18_20.md']
- **输出**: ['notes/methods_and_history.md']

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

## `methods_and_history.md` 输出要求

- 这是跨论文综合分析，不是逐篇摘录
- 建议保留以下标题，便于程序检查：
  - `## 经典方法分组`
  - `## 发展脉络`
  - `## 当前挑战`
  - `## 对本项目的启发`
- `发展脉络` 部分要显式吸收笔记里“方法发展脉络”的信息

## history 最小格式

`history/T011_iteration_1.md` 保持简短，至少包含：

```markdown
# T011 执行记录

## 任务信息
- 任务ID: T011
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
