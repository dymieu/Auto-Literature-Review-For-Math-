# 任务语义验证

主会话已经完成确定性检查；你只处理本任务剩余的语义判断。

## 当前任务

- **任务ID**: `T030`
- **任务描述**: 读取 literature_review_en.tex，以英文母语级学术论文标准润色：(1) 语法和用词准确性；(2) 学术写作风格；(3) 术语一致性；(4) 引用风格规范；(5) 句式结构和连贯性。修改后覆盖保存。
- **validator profile**: `en_latex_polish`
- **目标文件**: ['literature_review_en.tex']

## 已完成的确定性检查

- [ ] literature_review_en.tex

- `history/T030_iteration_1.md` 已存在
- 文件存在性 / 非空 / 基础格式检查已完成

## 仅检查这些语义点

1. 对英文 LaTeX 的整体质量按 `0-10` 打分；`9.0` 分以下一律判定为 `pass=false`
2. 重点检查英语学术表达、句法流畅性、术语统一、段落过渡与引用风格
3. 检查润色后是否改动了原有逻辑、引用或数学内容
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
  "task_id": "T030",
  "pass": true,
  "checks": {
    "profile": "en_latex_polish",
    "content_quality": "合格/不合格及简短原因",
    "task_alignment": "一致/不一致及简短原因"
  },
  "score": null,
  "strengths": [],
  "improvements": [],
  "reason": "全部检查通过"
}
