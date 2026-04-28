# 任务执行指令

## 当前任务

- **任务ID**: `T031`
- **描述**: 编译中英文两个 LaTeX 文件生成 PDF。(1) 中文版：xelatex → bibtex → xelatex ×2；(2) 英文版：pdflatex → bibtex → pdflatex ×2；(3) 验证 PDF 生成成功且内容完整；(4) 编译失败时分析日志修复问题。
- **优先级**: high
- **输入**: ['literature_review_cn.tex', 'literature_review_en.tex', 'references.bib']
- **输出**: ['literature_review_cn.pdf', 'literature_review_en.pdf']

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

## PDF 编译要求

- 中文稿使用时，按 `xelatex -> bibtex -> xelatex -> xelatex`
- 英文稿使用时，按 `pdflatex -> bibtex -> pdflatex -> pdflatex`
- 如果编译失败，先定位日志中的真实错误，再做最小修复
- 不要因为编译报错就擅自重写大段正文

## history 最小格式

`history/T031_iteration_1.md` 保持简短，至少包含：

```markdown
# T031 执行记录

## 任务信息
- 任务ID: T031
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
