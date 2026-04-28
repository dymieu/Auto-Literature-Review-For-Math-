# 任务执行指令

## 当前任务

- **任务ID**: `{task_id}`
- **描述**: {description}
- **优先级**: {priority}
- **输入**: {read_targets}
- **输出**: {write_targets}

## 本任务必需补充规则

{task_context}

## history 最小格式

`history/{task_id}_iteration_1.md` 保持简短，至少包含：

```markdown
# {task_id} 执行记录

## 任务信息
- 任务ID: {task_id}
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
