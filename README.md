# liter_review

一个面向 `Claude Code` / 兼容 `Codex` 工作流的自动化文献调研 skill。(偏向应用数学领域研究)  
它会围绕你的研究主题，串行组织检索、下载、阅读、分析、写作与 PDF 生成流程，并按不同档位在速度与质量之间做权衡。

## 这个 skill 能做什么

- 根据 `idea.md`或简单的一句话 确定研究主题自动展开文献调研
- 调用 `arxiv_search` 搜索并下载论文
- 调用 `pdf_reader` 预提取 PDF 文本
- 生成阅读笔记、综述提纲、参考文献表
- 输出中文综述 PDF
- 在 `max` 模式下额外输出英文 PDF，并执行确定性检查与语义 validator

## 三种模式

| 模式 | 论文数 | 任务数 | 验证机制 | 最终产物 |
| --- | ---: | ---: | --- | --- |
| `lite` | 10 | 8 | 无 | 中文 PDF |
| `pro` | 20 | 16 | 无 | 中文 PDF |
| `max` | 30 | 35 | 确定性检查 + 部分语义 validator | 中英文 PDF |

默认行为：

- 显式调用 `/liter_review -lite`、`/liter_review -pro`、`/liter_review -max`
- 如果只调用 `/liter_review`，默认走 `lite`

## 安装

这个 skill 预期被放在项目内的 `.claude/skills/` 目录下。

### 1) 克隆或复制到项目里

如果你把这个 skill 单独放在一个 GitHub 仓库中，推荐这样安装：

```bash
mkdir -p .claude/skills
git clone https://github.com/<your-name>/liter_review.git .claude/skills/liter_review
```

如果你是手动下载 ZIP 或直接复制文件夹，也请确保最终路径是：

```text
your-project/
└── .claude/
    └── skills/
        └── liter_review/
```

### 2) 安装依赖 skill

本 skill 依赖以下 companion skills / 脚本：

- `arxiv_search`
- `pdf_reader`

其中 `pdf_reader` 默认被引用为：

```text
.claude/skills/pdf_reader/pdf_reader.py
```

所以推荐把它也放在同一个项目下：

```text
your-project/
└── .claude/
    └── skills/
        ├── liter_review/
        └── pdf_reader/
```

如果你的环境里 `arxiv_search` 或 `pdf_reader` 不在这些位置，需要同步修改本 skill 的相关引用与工作流约定。

### 3) 安装运行环境

建议准备：

- `Python 3.10+`
- 可用的子代理 / agent delegation 能力
- LaTeX 工具链：`xelatex`、`pdflatex`、`bibtex`

说明：

- `lite` / `pro` / `max` 都会生成中文 PDF，因此都建议安装 LaTeX
- `max` 模式会显式检查 LaTeX 工具链是否可用

## 快速开始

### 1) 准备一个项目目录

最小建议结构：

```text
your-project/
├── idea.md
└── .claude/
    └── skills/
        ├── liter_review/
        └── pdf_reader/
```

其中 `idea.md` 里写清楚你的研究问题、背景、关键词或想解决的核心方向。

### 2) 在 Claude Code 中调用

```text
/liter_review -lite
```

或：

```text
/liter_review -pro
/liter_review -max
```

如果你只输入：

```text
/liter_review
```

默认会进入 `lite` 模式。

### 3) 等待工作流产出

运行后，skill 会在项目根目录下创建 `runs/`，并在某个本次运行目录（下文记为 `runs/<run-id>/`）中逐步产出：

- `runs/<run-id>/notes/`
- `runs/<run-id>/notes/papers/`
- `runs/<run-id>/data/`
- `runs/<run-id>/history/`
- `runs/<run-id>/literature_review.md`
- `runs/<run-id>/literature_review_cn.tex`
- `runs/<run-id>/literature_review_cn.pdf`
- `runs/<run-id>/references.bib`

`max` 模式还会额外生成英文 LaTeX / PDF，并在 `runs/<run-id>/research_tasks.json` 中维护任务状态。

## 工作流假设

这是一个**强约束、强编排**的 skill，不是一个随意聊天式 prompt。使用前请注意：

- 主会话只负责调度，不直接执行各 task 正文
- 每个 task 都应交给独立子代理
- task 必须严格串行执行，不能并行乱跑
- 不同 profile 的执行规则不同，不应混用

如果你的 agent 环境不支持子代理、脚本执行或稳定的文件工作流，这个 skill 可能无法按预期工作。

## 修改后如何重新生成 prompts

如果你改了 `references/task_definitions_*.md`、prompt 模板或模块化参考文件，可以重新生成 prompts：

```bash
python .claude/skills/liter_review/scripts/generate_prompts.py --profile lite
python .claude/skills/liter_review/scripts/generate_prompts.py --profile pro
python .claude/skills/liter_review/scripts/generate_prompts.py --profile max
```

也可以一次性生成全部：

```bash
python .claude/skills/liter_review/scripts/generate_prompts.py --profile all
```

## 仓库结构

```text
liter_review/
├── SKILL.md
├── lite.md
├── pro.md
├── max.md
├── prompts_lite/
├── prompts_pro/
├── prompts_max/
├── references/
└── scripts/
```

各文件职责：

- `SKILL.md`：入口，只负责选择 `lite / pro / max`
- `lite.md` / `pro.md` / `max.md`：各档位执行规则
- `references/`：任务定义、prompt 模板、模块化规则
- `scripts/`：prompt 生成、任务状态管理、确定性检查

## 适用场景

适合：

- 要快速搭一版中文综述：`lite`
- 想在速度和质量之间平衡：`pro`
- 想保留完整检查链路并输出中英文 PDF：`max`

不太适合：

- 没有 `idea.md`、研究主题还非常模糊的场景
- 不支持子代理调度的环境
- 只想做一次临时搜索、不需要完整综述产物的场景

## License

如果你准备把这个 skill 单独开源，建议在仓库根目录补充你自己的 `LICENSE`。
