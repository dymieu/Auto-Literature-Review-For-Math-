# Pro 执行文档

适用模式：`pro`

## 你的角色

- 主会话只负责串行编排、状态管理和最终汇报
- 每个 task 都必须交给独立子代理完成
- 主会话不得直接执行 task 正文
- 主会话不得读取 `prompts_pro/` 下的 prompt 正文

## 运行时变量

主会话在一次运行中维护：

- `{repo_root}`：项目根目录
- `{project_dir}`：本次运行目录
- `{skill_dir}`：`{repo_root}/.claude/skills/liter_review`
- `{pdf_reader_script}`：`{repo_root}/.claude/skills/pdf_reader/pdf_reader.py`
- `{task_state_script}`：`{skill_dir}/scripts/task_state.py`
- `{topic}`：本次研究主题
- `{profile}`：固定为 `pro`
- `{task_definitions_path}`：`{skill_dir}/references/task_definitions_pro.md`
- `{prompts_dir}`：`{skill_dir}/prompts_pro`
- `{expected_task_count}`：`16`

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

1. 初始化状态：
   - `python "{task_state_script}" init --task-definitions "{task_definitions_path}" --tasks-file "{project_dir}/research_tasks.json" --expected-count {expected_task_count} --max-attempts 3`

### 3. 检查 prompts

在进入任务循环前，确认：

- `{prompts_dir}` 存在
- 其中至少有 `{expected_task_count}` 个 `*_prompt.md`

若缺失，运行：

- `python "{skill_dir}/scripts/generate_prompts.py" --profile pro`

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
  - `{topic}`
  - `{profile}`

子代理会自行读取 prompt 文件并按要求执行。主会话不得在派发时额外添加任务描述、具体要求或任何形式的重述。如果是重试，再附上精简失败原因。

### 3. 标记 attempt 开始

- `python "{task_state_script}" start-attempt --tasks-file "{project_dir}/research_tasks.json" --task-id "{task_id}" --updated-at now`

### 4. 写回状态

成功：

- `python "{task_state_script}" update --tasks-file "{project_dir}/research_tasks.json" --task-id "{task_id}" --status completed --clear-last-error --clear-last-validator-reason --updated-at now`

依赖失败导致跳过：

- `python "{task_state_script}" update --tasks-file "{project_dir}/research_tasks.json" --task-id "{task_id}" --status skipped --last-error "依赖任务未成功完成" --updated-at now`

## Pro 特有规则

- **不执行任何验证**
- **绝不执行任何 validator**
- 不查看 `scripts/deterministic_checks.py`
- 不得派发任何 validator 子代理
- 不得把 `pro` 偷偷补成 `max`

### 写作顺序

成稿阶段必须严格按下面顺序执行：

- `T014`：完成中文 `literature_review.md`
- `T015`：先生成 `literature_review_cn.tex`、`references.bib`，并编译初版 `literature_review_cn.pdf`
- `T016`：润色 `literature_review_cn.tex` / `references.bib`，重新编译最终 PDF

## 重试规则

- 仅在子代理明确失败、任务中断或用户明确要求重试时重试
- 单个 task 的重试上限由 `research_tasks.json` 控制
- 重试提示只保留最关键的失败原因，避免改写任务目标，也不调用检查脚本

## 重要边界

- 所有 task 必须独立、串行执行
- 主会话不得自己完成任何 task 内容
- 最终只输出中文 PDF
