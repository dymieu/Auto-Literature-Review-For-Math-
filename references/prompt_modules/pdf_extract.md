## PDF 预提取要求

- 在 `{project_dir}` 下运行：
  `python "{pdf_reader_script}" --input notes/papers/ --output notes/papers/ --format md`
- 为每个 `XXX.pdf` 生成 `XXX_extracted.md`
- 生成 `data/pdf_extract_manifest.json`，至少记录：`success_count`、`failure_count`、`failed_files`、`fallback_strategy`
- 重试时优先复用已有且非空的 `*_extracted.md`，只补缺失或空文件
- 如果成功数明显偏低，先记录 warning 和回退策略；是否判定任务失败，以当前任务描述为准
