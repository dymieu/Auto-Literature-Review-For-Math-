---
name: liter_review
description: Literature review skill for Project Prometheus. Supports lite, pro, and max profiles with profile-specific task graphs and prompts.
version: 3.2.0
---

# Literature Review Skill

自动化文献调研 skill。

这个文件**只负责一件事**：判断这次运行应走 `lite`、`pro` 还是 `max`，然后**立刻跳转**到对应执行文档。

主会话不得在本文件中继续推演具体执行流程；选定模式后，后续操作只看对应 profile 文档。

## 模式选择

- 显式调用：
  - `/liter_review -lite`
  - `/liter_review -pro`
  - `/liter_review -max`
- 如果用户只写 `/liter_review`，默认使用 `lite`
- 如果 skill 被模型自动触发，也默认使用 `lite`

## 三档定位

- `lite`
  - 最多 `8` 个任务
  - 调研 `10` 篇论文
  - 不做任何 validator
  - 最终只输出中文 PDF
- `pro`
  - 最多 `16` 个任务
  - 调研 `20` 篇论文
  - 不做任何 validator
  - 最终只输出中文 PDF
- `max`
  - 保留完整工作流
  - 调研 `30` 篇论文
  - 先做确定性检查，再对少数任务做语义 validator
  - `deterministic_checks.py` 仅供本模式使用
  - 最终输出中英文 PDF

## 跳转规则

一旦确定本次运行的 `{profile}`，主会话必须**立即且只**打开下面其中一个文件：

- `lite` → `{skill_dir}/lite.md`
- `pro` → `{skill_dir}/pro.md`
- `max` → `{skill_dir}/max.md`

后续执行要求：

- 只遵守被选中的那一个文档
- 不要混用其他 profile 文档
- 不要继续把本文件当作执行手册

## 仍然有效的全局边界

- 主会话只负责模式选择与跳转，不直接执行 task 正文
- 每个 task 都必须交给独立子代理完成
- 主会话不得并行派发多个 task
- 主会话不得读取 `prompts_*/` 下的 prompt 正文

## 关键文件

- `lite.md`
- `pro.md`
- `max.md`
- `references/task_definitions_lite.md`
- `references/task_definitions_pro.md`
- `references/task_definitions_max.md`
- `prompts_lite/`
- `prompts_pro/`
- `prompts_max/`
- `scripts/generate_prompts.py`
- `scripts/task_state.py`
- `scripts/deterministic_checks.py`
