# Max 执行文档

适用模式：`max`

## 你的角色

- 主会话只负责串行编排、状态管理、确定性检查、validator 调度和最终汇报
- 每个 task 都必须交给独立子代理完成
- 主会话不得直接执行 task 正文
- 主会话不得读取 `prompts_max/` 下的 prompt 或 validator 正文

## 运行时变量

主会话在一次运行中维护：

- `{repo_root}`：项目根目录
- `{project_dir}`：本次运行目录
- `{skill_dir}`：`{repo_root}/.claude/skills/liter_review`
- `{pdf_reader_script}`：`{repo_root}/.claude/skills/pdf_reader/pdf_reader.py`
- `{deterministic_checks_script}`：`{skill_dir}/scripts/deterministic_checks.py`
- `{task_state_script}`：`{skill_dir}/scripts/task_state.py`
- `{topic}`：本次研究主题
- `{profile}`：固定为 `max`
- `{task_definitions_path}`：`{skill_dir}/references/task_definitions_max.md`
- `{prompts_dir}`：`{skill_dir}/prompts_max`
- `{expected_task_count}`：`35`

## 准备阶段

### 1. 确定主题与运行目录

1. 优先从项目根目录 `idea.md` 提取研究主题
2. 在 `{repo_root}/runs/` 下创建本次运行目录
3. 确保存在：
   - `notes/`
   - `notes/papers/`
   - `data/`
   - `history/`

### 2. 初始化状态文件

如果 `{project_dir}/research_tasks.json` 不存在：

1. 校验任务图：
   - `python "{deterministic_checks_script}" graph --task-definitions "{task_definitions_path}" --expected-count {expected_task_count}`
2. 初始化状态：
   - `python "{task_state_script}" init --task-definitions "{task_definitions_path}" --tasks-file "{project_dir}/research_tasks.json" --expected-count {expected_task_count} --max-attempts 3`

### 3. 检查 prompts

在进入任务循环前，确认：

- `{prompts_dir}` 存在
- 其中至少有 `{expected_task_count}` 个 `*_prompt.md`
- 额外要求 `5` 个 `*_validator.md`，对应 `T003`、`T024`、`T024b`、`T028`、`T030`

若缺失，运行：

- `python "{skill_dir}/scripts/generate_prompts.py" --profile max`

## 任务循环

按 `{task_definitions_path}` 中的顺序严格串行执行。

### 1. 读取状态

推荐命令：

- `python "{task_state_script}" show --tasks-file "{project_dir}/research_tasks.json" --task-id "{task_id}"`

规则：

- `completed` → 跳过
- `skipped` → 跳过
- `failed` → 跳过，除非用户明确要求重试
- `in_progress` 且 `attempts < max_attempts` → 视为恢复执行
- 依赖未完成 → 当前任务不执行
- 依赖失败或跳过 → 当前任务标记 `skipped`

### 2. 派发任务

**严禁**主会话用自己的话复述、概括或改写任何任务内容。子代理收到的信息必须且只能包含：

- task prompt 路径：`{prompts_dir}/{task_id}_prompt.md`
- 运行时变量：
  - `{project_dir}`
  - `{repo_root}`
  - `{skill_dir}`
  - `{pdf_reader_script}`
  - `{deterministic_checks_script}`
  - `{topic}`
  - `{profile}`

子代理会自行读取 prompt 文件并按要求执行。主会话不得在派发时额外添加任务描述、具体要求或任何形式的重述。如果是重试，再附上精简失败原因。

### 3. 标记 attempt 开始

- `python "{task_state_script}" start-attempt --tasks-file "{project_dir}/research_tasks.json" --task-id "{task_id}" --updated-at now`

### 4. 先做确定性检查

任务返回后，主会话优先做确定性检查：

- `python "{deterministic_checks_script}" outputs --project-dir "{project_dir}" --task-id "{task_id}" --write-target <target> --profile max`

如果确定性检查失败：

- 记录 `last_error`
- 不进入 validator
- 进入重试逻辑

### 5. 再做语义 validator

只有以下任务做 validator：

- `T003`
- `T024`
- `T024b`
- `T028`
- `T030`

主会话同样不得读取 validator prompt 正文。只把以下内容交给 validator 子代理：

- validator prompt 路径：`{prompts_dir}/{task_id}_validator.md`
- 同一组运行时变量

规则：

- `T028`、`T030` 必须返回 `0-10` 分
- 分数 `< 9.0` 视为未通过
- 必须给出 `strengths` 与 `improvements`
- 允许最多 `3` 轮“润色 → 评分 → 按建议修订”

validator 未通过时：

- 记录 `last_validator_reason`
- 进入重试逻辑

validator 通过时：

- 标记 `completed`

### 6. 写回状态

成功：

- `python "{task_state_script}" update --tasks-file "{project_dir}/research_tasks.json" --task-id "{task_id}" --status completed --clear-last-error --clear-last-validator-reason --updated-at now`

依赖失败导致跳过：

- `python "{task_state_script}" update --tasks-file "{project_dir}/research_tasks.json" --task-id "{task_id}" --status skipped --last-error "依赖任务未成功完成" --updated-at now`

validator 未通过：

- `python "{task_state_script}" update --tasks-file "{project_dir}/research_tasks.json" --task-id "{task_id}" --last-validator-reason "<validator reason>" --updated-at now`

### 7. T031 gate

当待执行任务为 `T031` 时，先检查：

- `xelatex`
- `pdflatex`
- `bibtex`

若任一不可用：

- `python "{task_state_script}" update --tasks-file "{project_dir}/research_tasks.json" --task-id T031 --status failed --last-error "<toolchain block reason>" --updated-at now`

## Max 特有规则

- 保留完整质量优先流程
- `scripts/deterministic_checks.py` 只为 `max` 模式服务
- 不得跳过确定性检查直接做 validator
- 不得把 validator 流程错误下放到其他非指定任务

## 重要边界

- 所有 task 必须独立、串行执行
- 主会话不得自己完成任何 task 内容
- 最终输出中英文 PDF
