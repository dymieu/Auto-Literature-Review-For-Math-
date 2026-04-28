# 任务语义验证

主会话已经完成确定性检查；你只处理本任务剩余的语义判断。

## 当前任务

- **任务ID**: `T028`
- **任务描述**: 读取 literature_review_cn.tex，以高质量中文学术论文标准进行润色：(1) 检查中文语言表达是否学术规范；(2) 检查 LaTeX 格式是否正确（公式编号、引用一致）；(3) 确保中文标点正确；(4) 术语前后一致；(5) 优化段落结构。修改后覆盖保存。
- **validator profile**: `cn_latex_polish`
- **目标文件**: ['literature_review_cn.tex']

## 已完成的确定性检查

- [ ] literature_review_cn.tex

- `history/T028_iteration_1.md` 已存在
- 文件存在性 / 非空 / 基础格式检查已完成

## 仅检查这些语义点

1. 对中文 LaTeX 的整体质量按 `0-10` 打分；`9.0` 分以下一律判定为 `pass=false`
2. 重点检查学术表达自然度、段落衔接、术语一致性、中文标点和 LaTeX 写作规范
3. 检查润色后是否引入了与原中文综述不一致的内容
4. 输出时必须填写：
   - `score`: 数值分数
   - `strengths`: 2-4 条优点
   - `improvements`: 3-5 条最关键的改进建议
5. `reason` 必须以 `得分 X/10；` 开头，并概括最关键的未达标问题或通过理由

## 边界

1. 只读取必要输出和极少量辅助输入。
2. 不要重做任务，不要修改文件。
3. `reason` 只写最关键、最可操作的问题。

## 输出格式

只输出一个 JSON 对象：

{
  "task_id": "T028",
  "pass": true,
  "checks": {
    "profile": "cn_latex_polish",
    "content_quality": "合格/不合格及简短原因",
    "task_alignment": "一致/不一致及简短原因"
  },
  "score": null,
  "strengths": [],
  "improvements": [],
  "reason": "全部检查通过"
}
