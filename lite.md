# Lite 执行文档

适用模式：`lite`

## 你的角色

- 主会话只负责串行编排和最终汇报
- 每个 task 都必须交给独立子代理完成
- 主会话不得直接执行 task 正文
- 主会话不得读取 `prompts_lite/` 下的 prompt 正文

## 运行时变量

主会话在一次运行中维护：

- `{repo_root}`：项目根目录
- `{project_dir}`：本次运行目录
- `{skill_dir}`：`{repo_root}/.claude/skills/liter_review`
- `{pdf_reader_script}`：`{repo_root}/.claude/skills/pdf_reader/pdf_reader.py`
- `{topic}`：本次研究主题
- `{profile}`：固定为 `lite`
- `{task_definitions_path}`：`{skill_dir}/references/task_definitions_lite.md`
- `{prompts_dir}`：`{skill_dir}/prompts_lite`
- `{expected_task_count}`：`8`

## 准备阶段

### 1. 确定主题与运行目录

1. 优先从项目根目录 `idea.md` 提取研究主题
2. 在 `{repo_root}/runs/` 下创建本次运行目录
3. 确保存在：
   - `notes/`
   - `notes/papers/`
   - `data/`
   - `history/`

### 2. 检查 prompts

在进入任务循环前，确认：

- `{prompts_dir}` 存在
- 其中至少有 `{expected_task_count}` 个 `*_prompt.md`

若缺失，运行：

- `python "{skill_dir}/scripts/generate_prompts.py" --profile lite`

## 任务循环

按 `{task_definitions_path}` 中的顺序从 `T001` 串行执行到 `T008`。

### 1. 派发任务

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

### 2. 失败处理

- 若当前 task 成功完成，直接进入下一个 task
- 若当前 task 失败，可基于精简失败原因立即重派
- 不记录、不读取、也不更新任何任务状态文件

## Lite 特有规则

- **不执行任何验证**
- **绝不执行任何 validator**
- 不查看 `scripts/deterministic_checks.py`
- 不读取、不创建、也不更新 `research_tasks.json`
- 不调用 `scripts/task_state.py`
- 不得派发任何 validator 子代理
- 不得把 `lite` 偷偷补成 `max`

### 写作顺序

收尾阶段必须严格按下面顺序执行：

- `T006`：写中文 `literature_review.md`
- `T007`：先生成 `literature_review_cn.tex` 和 `references.bib`，再编译初版 `literature_review_cn.pdf`
- `T008`：润色 `literature_review_cn.tex` / `references.bib`，重新编译最终 PDF

### 默认提速策略

- 省略全部状态落盘、状态读取和状态恢复逻辑
- 若 `*_extracted.md` 可用，优先只读提取文本；仅在关键信息缺失时回退到 PDF
- `T003/T004` 只重点扫读 `Abstract / Introduction / Method / Experiment / Conclusion`，不做全文精读
- `T006` 先快速搭骨架再补段落，不在 Markdown 阶段过度润色
- `T007/T008` 只做最小必要修改，避免大段返工

## 重试规则

- 仅当子代理明确报告失败、任务中断或用户明确要求重试时重试
- 默认每个 task 最多重试 `1` 次；若仍失败，直接向用户汇报阻塞
- 重试时只附带精简失败原因，不补发 validator 指令，也不调用检查脚本

## 重要边界

- 所有 task 必须独立、串行执行
- 主会话不得自己完成任何 task 内容
- 最终只输出中文 PDF
