# 任务执行指令

## 当前任务

- **任务ID**: `T007`
- **描述**: 按 T004 标准精读论文 9-10，输出 `notes/deep_09_10.md`。
- **优先级**: high
- **输入**: ['notes/papers/009_extracted.md', 'notes/papers/010_extracted.md', 'notes/papers/009.pdf', 'notes/papers/010.pdf']
- **输出**: ['notes/deep_09_10.md']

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

## 精读笔记要求

- 优先读取 `notes/papers/NNN_extracted.md`；若缺失或为空，再回退到对应 PDF
- 必须仔细读取 Introduction 和 Related Work，并把领域发展脉络单独写入笔记
- 输出文件使用下面这些标题，便于后续确定性检查：
  - `## 基本信息`
  - `## 核心问题`
  - `## 主要方法`
  - `## 关键结果`
  - `## 数学内容`
  - `## 局限性`
  - `## 方法发展脉络`
  - `## 与其他工作的关系`
  - `## 对我们的启发`
  - `## 标签`

## history 最小格式

`history/T007_iteration_1.md` 保持简短，至少包含：

```markdown
# T007 执行记录

## 任务信息
- 任务ID: T007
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
