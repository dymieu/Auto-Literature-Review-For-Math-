---
name: pdf_reader
description: PDF text extraction skill. Extracts text from PDF files and saves as structured Markdown files for downstream analysis.
version: 1.0.0
---

# PDF Reader Skill

从 PDF 文件中提取文本内容，保存为结构化 Markdown 文件，供下游阅读任务使用。

## 依赖

依赖 `PyPDF2` 和 `pdfminer.six`（已在 `arxiv_search` skill 的 `requirements.txt` 中声明并安装）。如未安装：

```bash
pip install PyPDF2 pdfminer.six
```

## 调用方式

```bash
python .claude/skills/pdf_reader/pdf_reader.py --input <路径> --output <路径> [选项]
```

## 参数

| 参数 | 必需 | 说明 | 默认值 |
|------|------|------|--------|
| `--input` | 是 | 单个 PDF 文件或包含 PDF 的目录 | - |
| `--output` | 是 | 输出文件路径（单文件模式）或输出目录（目录模式） | - |
| `--format` | 否 | 输出格式：`md` 或 `txt` | `md` |
| `--max-pages` | 否 | 每个 PDF 最多提取页数（0=全部） | `0` |
| `--encoding` | 否 | 输出文件编码 | `utf-8` |

## 使用示例

```bash
# 单文件提取
python pdf_reader.py --input notes/papers/001.pdf --output notes/papers/001_extracted.md

# 批量提取整个目录
python pdf_reader.py --input notes/papers/ --output notes/papers/ --format md

# 限制页数
python pdf_reader.py --input paper.pdf --output paper.md --max-pages 20
```

## 输出格式（Markdown）

```markdown
# [PDF 文件名]

## 元数据
- 源文件: [原始路径]
- 页数: [总页数]
- 提取时间: [时间戳]

## 正文

[第1页内容]

--- PAGE BREAK ---

[第2页内容]

...
```

## 提取引擎

采用双引擎 fallback 策略：
1. 优先使用 **PyPDF2**（速度快）
2. PyPDF2 失败时回退到 **pdfminer.six**（质量高、兼容性好）

## 与 liter_review 集成

`liter_review` skill 在 T004（下载 PDF）完成后、T005（精读）开始前，调用本 skill 对 `notes/papers/` 下的所有 PDF 执行批量文本预提取。下游阅读任务优先读取生成的 `_extracted.md` 文件，减少 agent 对 PDF 的直接操作。
