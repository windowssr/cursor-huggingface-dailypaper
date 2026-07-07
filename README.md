# Hugging Face Daily Papers Skill — 使用文档

Cursor Agent Skill，用于从 [Hugging Face Daily Papers](https://huggingface.co/papers) 自动拉取论文、生成日报、下载 PDF/Markdown，以及按领域/关键词做深度解读。

## 从 Gitee 安装（推荐）

```bash
# 克隆到 Cursor 个人 skills 目录（所有项目可用）
git clone https://gitee.com/windowssr/cursor-huggingface-dailypaper.git ~/.cursor/skills/huggingface-daily-papers

# Windows PowerShell
git clone https://gitee.com/windowssr/cursor-huggingface-dailypaper.git "$env:USERPROFILE\.cursor\skills\huggingface-daily-papers"
```

克隆后重启 Cursor 或新开 Agent 对话即可使用。更新 skill：

```bash
cd ~/.cursor/skills/huggingface-daily-papers && git pull
```

### 项目侧配置（可选）

在你的**项目根目录**创建 `.cursor/hf-papers-watch.json`，控制报告保存、下载路径、关注领域等（见 [第 7 节](#7-项目配置hf-papers-watchjson)）。

---

## 目录

1. [功能概览](#1-功能概览)
2. [安装与目录结构](#2-安装与目录结构)
3. [在 Cursor 中如何使用](#3-在-cursor-中如何使用)
4. [功能一：Daily Paper 日报](#4-功能一daily-paper-日报)
5. [功能二：领域 / 关键词深度解读](#5-功能二领域--关键词深度解读)
6. [功能三：单篇 / 领域论文解读](#6-功能三单篇--领域论文解读)
7. [项目配置（hf-papers-watch.json）](#7-项目配置hf-papers-watchjson)
8. [功能四：下载论文 PDF / Markdown](#8-功能四下载论文-pdf--markdown)
9. [命令行脚本参考](#9-命令行脚本参考)
10. [报告输出与自动保存](#10-报告输出与自动保存)
11. [Prompt 示例库](#11-prompt-示例库)
12. [常见问题](#12-常见问题)
13. [进阶：自动化与集成](#13-进阶自动化与集成)

---

## 1. 功能概览

| 能力 | 说明 | 典型耗时 |
|------|------|----------|
| **Daily 日报** | 拉取当日 trending 论文，按主题聚类，输出结构化 digest 并自动保存 | 1–3 分钟 |
| **领域追踪** | 按关键词/领域搜索 + 近期 daily 补充，输出综述或深度报告 | 3–10 分钟 |
| **单篇解读** | 给定 HF/arXiv 链接或 ID，拉 metadata + 全文做详细分析 | 2–5 分钟 |
| **论文下载** | 下载 PDF（arXiv）和/或 Markdown（HF），支持批量下载 daily 列表 | 视网络而定 |

数据来源均为 Hugging Face 公开 API + arXiv PDF，**读取/下载不需要 HF Token**。

---

## 2. 安装与目录结构

### 2.1 安装位置

克隆或复制到 Cursor **个人 skills 目录**（所有项目可用）：

| 系统 | 路径 |
|------|------|
| Windows | `%USERPROFILE%\.cursor\skills\huggingface-daily-papers\` |
| macOS / Linux | `~/.cursor/skills/huggingface-daily-papers/` |

> **注意**：不要放在 `~/.cursor/skills-cursor/`，那是 Cursor 内置 skill 目录。

### 2.2 目录结构

```
huggingface-daily-papers/
├── SKILL.md              # Agent 工作流（Cursor 自动读取）
├── README.md             # 本使用文档（给人看）
├── reference.md          # API 技术参考
├── .gitignore
└── scripts/
    └── fetch_papers.py   # 数据抓取 / 下载脚本（Python 3，无第三方依赖）
```

### 2.3 环境要求

| 依赖 | 要求 |
|------|------|
| Cursor | 支持 Agent Skills 的版本 |
| Python | 3.9+（命令行脚本需要） |
| 网络 | 能访问 `huggingface.co` 和 `arxiv.org` |
| HF Token | 不需要（只读论文） |

### 2.4 验证安装

```powershell
# Windows
python "$env:USERPROFILE\.cursor\skills\huggingface-daily-papers\scripts\fetch_papers.py" daily --limit 3

# macOS / Linux
python ~/.cursor/skills/huggingface-daily-papers/scripts/fetch_papers.py daily --limit 3
```

若返回 JSON 格式的论文列表，说明安装和网络均正常。

---

## 3. 在 Cursor 中如何使用

### 3.1 自动触发

当你在对话中提到以下内容时，Agent 会自动加载本 skill：

- daily paper / daily papers / 论文日报
- paper digest / research roundup / arXiv 趋势
- 下载论文 / download papers
- 关注某领域 / 搜索关键词 / 详细解读论文

### 3.2 手动引用

```
使用 huggingface-daily-papers skill，帮我总结今天的 daily papers
```

### 3.3 使用 Agent 模式

本 skill 需要 Agent **执行脚本或 curl 拉取真实数据**，请使用 **Agent 模式**（非 Ask 只读模式）。

---

## 4. 功能一：Daily Paper 日报

### 4.1 做什么

1. 从 HF API 拉取指定日期的 Daily Papers（默认 trending）
2. 按主题聚类（LLM、VLA、Diffusion、RAG、Safety 等）
3. 写结构化 digest 并**自动保存**到文件

### 4.2 同日不重复生成（默认）

若 `{report_path}/{YYYY-MM-DD}.md` **已存在**，Agent **不会**重新拉取或覆盖，直接读取已有报告回复。

只有你说「**重新生成**」「**更新报告**」时才会覆盖。配置项：`skip_existing_report`（默认 `true`）。

### 4.3 基础用法

```
帮我总结今天的 Hugging Face daily papers
```

```
总结 2026-07-07 的 daily papers，但我只关心 world models 和 VLA
```

```
重新生成今天的 daily papers 报告
```

### 4.4 报告格式（固定）

保存路径：`hf-papers/reports/daily/{YYYY-MM-DD}.md`

**必须包含以下五个章节（顺序固定）：**

| 章节 | 内容 |
|------|------|
| **Executive summary** | 3–5 句话概括当日主线 |
| **概览** | 全部论文表格（论文 \| 主题 \| ↑ \| 一句话），按 upvotes 排序 |
| **解读** | 按主题分组，每篇：问题 → 方法 → 结果 → 为何关注 |
| **Trend signals** | 3–5 条跨论文趋势 |
| **Worth a deeper read** | Top 3–5 推荐深读及理由 |

示例文件名：`hf-papers/reports/daily/2026-07-07.md`

```
# Daily Papers Digest — 2026-07-07

## Executive summary
...

## 概览
| 论文 | 主题 | ↑ | 一句话 |
...

## 解读
### LLM / Agent
**[Title](url)** · `id` · ↑18
- **问题：** ...
- **方法：** ...
- **结果：** ...
- **为何关注：** ...

## Trend signals
- ...

## Worth a deeper read
1. **[Title](url)** — ...
```

---

## 5. 功能二：领域 / 关键词深度解读

### 5.1 两种深度

| 模式 | 说明 |
|------|------|
| **overview** | 5–10 篇，每篇一段综述 |
| **deep** | 2–5 篇，完整结构化 breakdown |

```
deep 模式：深度解读最近 trending 的 VLA 论文，重点看 3 篇
```

---

## 6. 功能三：单篇 / 领域论文解读

解读报告保存到：**`hf-papers/deep-dives/`**

| 类型 | 文件名示例 |
|------|-----------|
| 单篇解读 | `2607.02642-gigaworld.md` |
| 领域综述 | `2026-07-07-world-models.md` |

支持的输入：`huggingface.co/papers/{id}`、`arxiv.org/abs/{id}`、 bare `{id}`

```
详细解读 https://huggingface.co/papers/2607.02642
```

内容获取顺序：HF metadata → HF markdown → arXiv 摘要/PDF。

---

## 7. 项目配置（hf-papers-watch.json）

在**项目根目录**创建：

```
{你的项目}/.cursor/hf-papers-watch.json
```

### 完整配置示例

```json
{
  "keywords": ["VLA", "world models", "embodied AI"],
  "themes": ["robotics", "diffusion"],
  "depth": "overview",
  "language": "zh",
  "root_path": "hf-papers",
  "report_path": "hf-papers/reports/daily",
  "download_path": "hf-papers/downloads/daily",
  "paper_download_path": "hf-papers/downloads/papers",
  "deep_dive_path": "hf-papers/deep-dives",
  "save_reports": true,
  "skip_existing_report": true,
  "download_format": "both"
}
```

### 字段说明

| 字段 | 默认值 | 说明 |
|------|--------|------|
| `root_path` | `hf-papers` | 所有输出的根目录 |
| `report_path` | `hf-papers/reports/daily` | **日报** |
| `download_path` | `hf-papers/downloads/daily` | **批量下载**（自动加 `{date}/` 子目录） |
| `paper_download_path` | `hf-papers/downloads/papers` | **单篇下载** |
| `deep_dive_path` | `hf-papers/deep-dives` | **论文解读 / 领域报告** |
| `save_reports` | `true` | 是否自动保存 |
| `skip_existing_report` | `true` | 同日日报已存在则跳过 |
| `download_format` | `both` | `pdf` / `markdown` / `both` |

### 推荐项目目录结构

```
your-project/
├── .cursor/
│   └── hf-papers-watch.json
└── hf-papers/
    ├── reports/daily/           # 日报
    │   └── 2026-07-07.md
    ├── downloads/
    │   ├── daily/2026-07-07/    # 批量下载
    │   │   └── 2607.02642.pdf
    │   └── papers/              # 单篇下载
    │       └── 2607.02642.pdf
    └── deep-dives/              # 论文解读
        ├── 2026-07-07-world-models.md
        └── 2607.02642-gigaworld.md
```

---

## 8. 功能四：下载论文 PDF / Markdown

### 8.1 HF 有没有 PDF 下载 API？

**没有。** Hugging Face 只提供：

| 内容 | 来源 | URL |
|------|------|-----|
| 元数据 | HF | `GET /api/papers/{id}` |
| Markdown | HF | `GET /papers/{id}.md` |
| **PDF** | **arXiv** | `https://arxiv.org/pdf/{id}.pdf` |

### 8.2 默认下载路径

| 场景 | 路径（相对项目根） |
|------|-------------------|
| 单篇 | `{paper_download_path}/{id}.pdf` |
| 批量 daily | `{download_path}/{YYYY-MM-DD}/{id}.pdf` |

默认：`hf-papers/downloads/papers/` 与 `hf-papers/downloads/daily/2026-07-07/`

### 8.3 对话用法

```
总结今天的 daily papers，并把 PDF 下载到 hf-papers/downloads/daily/
```

```
下载 GigaWorld-1 这篇论文的 PDF
```

```
批量下载今天 daily papers 的 PDF，只要 top 10
```

---

## 9. 命令行脚本参考

脚本路径：`~/.cursor/skills/huggingface-daily-papers/scripts/fetch_papers.py`

### 9.1 拉取数据

```bash
python fetch_papers.py daily --date 2026-07-07 --sort trending --limit 50
python fetch_papers.py search "world model robot" --limit 20
python fetch_papers.py metadata 2607.02642
python fetch_papers.py markdown 2607.02642
```

### 9.2 下载论文

```bash
# 单篇：PDF + Markdown
python fetch_papers.py download 2607.02642 -o papers --format both

# 仅 PDF（从 arXiv）
python fetch_papers.py download 2607.02642 -o papers --format pdf

# 批量下载某日 daily papers（自动建日期子目录）
python fetch_papers.py download-daily --date 2026-07-07 -o hf-papers/downloads/daily --format pdf --limit 20

# 文件名含标题 slug
python fetch_papers.py download 2607.02642 -o papers --use-title
```

### 9.3 curl 备选

```bash
curl "https://huggingface.co/api/daily_papers?limit=20&sort=publishedAt&date=2026-07-07"
curl "https://huggingface.co/api/papers/2607.02642"
curl "https://huggingface.co/papers/2607.02642.md"
curl -L -o paper.pdf "https://arxiv.org/pdf/2607.02642.pdf"
```

---

## 10. 报告输出与自动保存

- 生成 digest 后**默认保存**为 Markdown
- **同日已存在则跳过**（`skip_existing_report: true`）
- 保存后在对话中告知**绝对路径**

路径优先级：prompt 指定 > 配置 > 默认 `hf-papers/reports/daily/{date}.md`

---

## 11. Prompt 示例库

### 日报

```
今天的 HF daily papers 日报，中文
```

```
重新生成今天的 daily papers 报告
```

### 下载

```
总结今天的 daily papers，并下载所有 PDF 到 hf-papers/downloads/daily/
```

```
只下载 2607.02642 的 PDF
```

### 领域 / 单篇

```
deep 模式：最近一周 world model 相关论文，解读 top 3
```

```
读 https://huggingface.co/papers/2607.02642 ，评估是否值得复现
```

---

## 12. 常见问题

### Q1: 为什么爬到了旧论文（SkillOpt、LlamaFactory 等）？

**不是日期选错，而是 `sort=trending` 用错了。**

| sort | 含义 |
|------|------|
| **`publishedAt`（默认）** | 当天提交到 Daily Papers 的论文 ✅ |
| `trending` | 全站历史累计 upvote 最高的老论文 ❌ |

正确用法：

```bash
python fetch_papers.py daily --date 2026-07-07 --sort publishedAt --limit 50
```

若已有错误报告，说「**重新生成** 2026-07-07 的 daily papers」即可覆盖。

### Q2: 今天的报告为什么没重新生成？

默认 `skip_existing_report: true`。若 `hf-papers/reports/daily/2026-07-07.md` 已存在，会直接读已有文件。说「重新生成」即可覆盖。

### Q3: PDF 从哪里下载？

HF 不提供 PDF。Skill 从 arXiv 下载：`https://arxiv.org/pdf/{id}.pdf`。

### Q4: 下载路径在哪改？

编辑项目 `.cursor/hf-papers-watch.json` 的 `download_path`，或在 prompt 里指定路径。

### Q5: 网络报错？

需能访问 `huggingface.co` 和 `arxiv.org`。检查代理后在终端跑 `fetch_papers.py daily --limit 3` 验证。

### Q6: 和 huggingface-papers 官方 skill 的区别？

| Skill | 侧重 |
|-------|------|
| **huggingface-daily-papers**（本 skill） | 日报、领域追踪、自动保存、批量下载 |
| **huggingface-papers**（HF 官方） | 单篇 lookup、metadata API |

---

## 13. 进阶：自动化与集成

定时日报 prompt 示例：

```
生成今日 daily papers 报告，保存到 reports/daily-papers/{date}.md
若文件已存在则跳过
```

组合 workflow：

```
先出今日 daily digest，再下载 top 5 的 PDF
```

---

## 附录

| 资源 | URL |
|------|-----|
| 本仓库（Gitee） | https://gitee.com/windowssr/cursor-huggingface-dailypaper |
| HF Daily Papers | https://huggingface.co/papers |
| Daily Papers API | https://huggingface.co/api/daily_papers |
| API 参考 | [reference.md](reference.md) |
| Agent 工作流 | [SKILL.md](SKILL.md) |

---

*文档版本：2026-07-07 · skill：`huggingface-daily-papers`*
