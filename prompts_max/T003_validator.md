# 任务语义验证

主会话已经完成确定性检查；你只处理本任务剩余的语义判断。

## 当前任务

- **任务ID**: `T003`
- **任务描述**: 整理 `data/literature_db.json` 中的论文，去重并按照 `relevance_score` 降序排序（理论论文相关度加上 2，如果一篇论文属于多个分类，则取最高相关度），确保每篇论文的元数据完整，保留前 30 篇。排序完成后，为保留的论文连续回填 `rank: 1..30`，并保持增强字段与原始元数据字段同时存在。
- **validator profile**: `sorting_semantic`
- **目标文件**: ['data/literature_db.json']

## 已完成的确定性检查

- [ ] data/literature_db.json

- `history/T003_iteration_1.md` 已存在
- 文件存在性 / 非空 / 基础格式检查已完成

## 仅检查这些语义点

1. 检查前 30 篇保留论文是否整体上仍与研究主题高度相关
2. 如果多篇论文分数接近，检查排序是否明显违背题目相关性
3. 检查去重后是否把同一工作不同版本错误地拆成多篇

## 边界

1. 只读取必要输出和极少量辅助输入。
2. 不要重做任务，不要修改文件。
3. `reason` 只写最关键、最可操作的问题。

## 输出格式

只输出一个 JSON 对象：

{
  "task_id": "T003",
  "pass": true,
  "checks": {
    "profile": "sorting_semantic",
    "content_quality": "合格/不合格及简短原因",
    "task_alignment": "一致/不一致及简短原因"
  },
  "score": null,
  "strengths": [],
  "improvements": [],
  "reason": "全部检查通过"
}
