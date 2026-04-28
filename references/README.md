# liter_review references

当前 `references/` 目录按“共享模板 + 三档定义”组织：

- `task_definitions_lite.md`：`lite` 模式 8 个任务
- `task_definitions_pro.md`：`pro` 模式 16 个任务
- `task_definitions_max.md`：`max` 模式 35 个任务
- `task_prompt_template.md`：任务 prompt 模板
- `validator_prompt_template.md`：validator prompt 模板
- `prompt_profiles/`：三档模式的简短全局约束
- `prompt_modules/`：可按任务组合注入的局部规则
- `validator_profiles/`：仅 `max` 模式使用的语义 validator 规则

说明：

- 三档不只 task graph 不同，prompt 内容也不同
- 三档主会话的调度规则写在 skill 根目录下的 `lite.md`、`pro.md`、`max.md`
- `scripts/deterministic_checks.py` 只给 `max` 模式使用
- 生成逻辑由 `scripts/generate_prompts.py` 负责
- 当前输出目录：
  - `prompts_lite/`
  - `prompts_pro/`
  - `prompts_max/`
