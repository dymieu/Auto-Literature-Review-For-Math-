# 任务语义验证

主会话已经完成确定性检查；你只处理本任务剩余的语义判断。

## 当前任务

- **任务ID**: `{task_id}`
- **任务描述**: {description}
- **validator profile**: `{validator_profile}`
- **目标文件**: {write_targets}

## 已完成的确定性检查

{write_targets_checklist}

- `history/{task_id}_iteration_1.md` 已存在
- 文件存在性 / 非空 / 基础格式检查已完成

## 仅检查这些语义点

{validator_rules}

## 边界

1. 只读取必要输出和极少量辅助输入。
2. 不要重做任务，不要修改文件。
3. `reason` 只写最关键、最可操作的问题。

## 输出格式

只输出一个 JSON 对象：

{
  "task_id": "{task_id}",
  "pass": true,
  "checks": {
    "profile": "{validator_profile}",
    "content_quality": "合格/不合格及简短原因",
    "task_alignment": "一致/不一致及简短原因"
  },
  "score": null,
  "strengths": [],
  "improvements": [],
  "reason": "全部检查通过"
}
