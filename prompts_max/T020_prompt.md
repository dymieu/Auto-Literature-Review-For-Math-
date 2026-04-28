# 任务执行指令

## 当前任务

- **任务ID**: `T020`
- **描述**: 读取所有阅读笔记（notes/*.md），分析识别研究领域的经典方法和发展脉络，将总结报告保存为 notes/methods_and_history.md。**特别注意**：综合所有笔记中"方法发展脉络"段落收集到的领域历史信息（来自各论文的 Introduction/Related Work），构建从领域起源到现状的完整发展图景。
- **优先级**: high
- **输入**: ['notes/001.md', 'notes/002.md', 'notes/003.md', 'notes/004.md', 'notes/005.md', 'notes/006.md', 'notes/007.md', 'notes/008.md', 'notes/009.md', 'notes/010.md', 'notes/batch_11_14.md', 'notes/batch_15_18.md', 'notes/batch_19_22.md', 'notes/batch_23_26.md', 'notes/batch_27_30.md']
- **输出**: ['notes/methods_and_history.md']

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

## `methods_and_history.md` 输出要求

- 这是跨论文综合分析，不是逐篇摘录
- 建议保留以下标题，便于程序检查：
  - `## 经典方法分组`
  - `## 发展脉络`
  - `## 当前挑战`
  - `## 对本项目的启发`
- `发展脉络` 部分要显式吸收笔记里“方法发展脉络”的信息

## history 最小格式

`history/T020_iteration_1.md` 保持简短，至少包含：

```markdown
# T020 执行记录

## 任务信息
- 任务ID: T020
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
