# Hugging Face Daily Papers Skill — 使用文档

Cursor Agent Skill：从 [Hugging Face Daily Papers](https://huggingface.co/papers) 拉取论文、生成日报、下载 PDF/Markdown、做领域/单篇深度解读。

## 快速参考

| 用途 | 保存位置 | 示例 |
|------|----------|------|
| **日报** | `hf-papers/reports/daily/` | `2026-07-07.md` |
| **批量下载** | `hf-papers/downloads/daily/{date}/` | `2607.02642.pdf` |
| **单篇下载** | `hf-papers/downloads/papers/` | `2607.02642.pdf` |
| **论文解读** | `hf-papers/deep-dives/` | `2607.02642-gigaworld.md` |

拉取当日论文务必用 **`--sort publishedAt`**，不要用 `trending`（会拉到全站历史热门老论文）。

---

## 从 Gitee 安装

```bash
git clone https://gitee.com/windowssr/cursor-huggingface-dailypaper.git ~/.cursor/skills/huggingface-daily-papers

# Windows PowerShell
git clone https://gitee.com/windowssr/cursor-huggingface-dailypaper.git "$env:USERPROFILE\.cursor\skills\huggingface-daily-papers"
```

更新：`cd ~/.cursor/skills/huggingface-daily-papers && git pull`

在项目根目录创建 `.cursor/hf-papers-watch.json` 配置路径与关注领域（见 [第 7 节](#7-项目配置)）。

---

## 目录

1. [功能概览](#1-功能概览)
2. [安装与 Skill 仓库结构](#2-安装与-skill-仓库结构)
3. [在 Cursor 中使用](#3-在-cursor-中使用)
4. [Daily Paper 日报](#4-daily-paper-日报)
5. [领域 / 关键词深度解读](#5-领域--关键词深度解读)
6. [单篇论文解读](#6-单篇论文解读)
7. [项目配置](#7-项目配置)
8. [下载 PDF / Markdown](#8-下载-pdf--markdown)
9. [命令行脚本](#9-命令行脚本)
10. [Prompt 示例](#10-prompt-示例)
11. [常见问题](#11-常见问题)

---

## 1. 功能概览

| 能力 | 说明 |
|------|------|
| **Daily 日报** | 拉取**当日**提交的 Daily Papers，五段式报告，自动保存 |
| **领域追踪** | 关键词搜索 + 近期 daily 补充，输出到 `deep-dives/` |
| **单篇解读** | 给定 HF/arXiv 链接，深度分析，保存到 `deep-dives/` |
| **论文下载** | PDF（arXiv）+ Markdown（HF），批量或单篇 |

不需要 HF Token（只读）。

---

## 2. 安装与 Skill 仓库结构

### 安装位置

| 系统 | 路径 |
|------|------|
| Windows | `%USERPROFILE%\.cursor\skills\huggingface-daily-papers\` |
| macOS / Linux | `~/.cursor/skills/huggingface-daily-papers/` |

> 不要放在 `~/.cursor/skills-cursor/`（Cursor 内置目录）。

### Skill 仓库内容

```
huggingface-daily-papers/
├── SKILL.md           # Agent 工作流
├── README.md          # 本文件
├── reference.md       # API 参考
└── scripts/
    └── fetch_papers.py
```

### 验证

```bash
python ~/.cursor/skills/huggingface-daily-papers/scripts/fetch_papers.py daily --date 2026-07-07 --sort publishedAt --limit 3
```

---

## 3. 在 Cursor 中使用

**Agent 模式**下，提到以下关键词会自动加载 skill：

- daily paper / 论文日报 / paper digest
- 下载论文 / download papers
- 详细解读 / 关注某领域

也可显式说：`使用 huggingface-daily-papers skill，总结今天的 daily papers`

---

## 4. Daily Paper 日报

### 拉取规则

```bash
# ✅ 正确：当天提交的论文
python fetch_papers.py daily --date 2026-07-07 --sort publishedAt --limit 50

# ❌ 错误：全站历史热门（SkillOpt、LlamaFactory 等老论文）
python fetch_papers.py daily --date 2026-07-07 --sort trending
```

### 同日不重复生成

若 `hf-papers/reports/daily/{date}.md` 已存在，默认**不覆盖**。说「重新生成」才会更新。

### 报告格式（固定五段）

保存：`hf-papers/reports/daily/{YYYY-MM-DD}.md`

| # | 章节 | 内容 |
|---|------|------|
| 1 | **Executive summary** | 3–5 句概括 |
| 2 | **概览** | 表格：论文 \| 主题 \| ↑ \| 一句话 |
| 3 | **解读** | 按主题：问题 → 方法 → 结果 → 为何关注 |
| 4 | **Trend signals** | 跨论文趋势 |
| 5 | **Worth a deeper read** | Top 3–5 推荐 |

### 示例 Prompt

```
帮我总结今天的 Hugging Face daily papers
```

```
总结 2026-07-07 的 daily papers，只关心 world models 和 VLA
```

```
重新生成 2026-07-07 的 daily papers 报告
```

---

## 5. 领域 / 关键词深度解读

| 模式 | 说明 |
|------|------|
| **overview** | 5–10 篇，每篇一段 |
| **deep** | 2–5 篇，完整 breakdown |

保存：`hf-papers/deep-dives/{YYYY-MM-DD}-{topic-slug}.md`

```
deep 模式：最近一周 world model 相关论文，解读 top 3
```

---

## 6. 单篇论文解读

保存：`hf-papers/deep-dives/{id}-{short-title}.md`

支持：`huggingface.co/papers/{id}`、`arxiv.org/abs/{id}`、 bare `{id}`

```
详细解读 https://huggingface.co/papers/2607.02642
```

---

## 7. 项目配置

路径：`{项目根}/.cursor/hf-papers-watch.json`

```json
{
  "keywords": ["VLA", "world models"],
  "themes": ["robotics"],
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

### 项目输出目录

```
your-project/
├── .cursor/hf-papers-watch.json
└── hf-papers/
    ├── reports/daily/              # 日报
    │   └── 2026-07-07.md
    ├── downloads/
    │   ├── daily/2026-07-07/     # 批量下载
    │   └── papers/               # 单篇下载
    └── deep-dives/               # 论文解读
        ├── 2026-07-07-world-models.md
        └── 2607.02642-gigaworld.md
```

| 配置项 | 用途 |
|--------|------|
| `report_path` | 日报 |
| `download_path` | 批量下载（脚本自动加 `{date}/` 子目录） |
| `paper_download_path` | 单篇下载 |
| `deep_dive_path` | 解读 / 领域报告 |
| `skip_existing_report` | 同日日报已存在则跳过 |

---

## 8. 下载 PDF / Markdown

HF **不提供 PDF API**，PDF 来自 arXiv。

| 格式 | 来源 |
|------|------|
| PDF | `https://arxiv.org/pdf/{id}.pdf` |
| Markdown | `https://huggingface.co/papers/{id}.md` |

```
总结今天的 daily papers，并把 PDF 下载到 hf-papers/downloads/daily/
```

```
只下载 2607.02642 的 PDF
```

---

## 9. 命令行脚本

路径：`~/.cursor/skills/huggingface-daily-papers/scripts/fetch_papers.py`

```bash
# 拉取当日论文
python fetch_papers.py daily --date 2026-07-07 --sort publishedAt --limit 50

# 搜索
python fetch_papers.py search "world model" --limit 20

# 元数据 / 全文
python fetch_papers.py metadata 2607.02642
python fetch_papers.py markdown 2607.02642

# 单篇下载
python fetch_papers.py download 2607.02642 -o hf-papers/downloads/papers --format both

# 批量下载某日 daily
python fetch_papers.py download-daily --date 2026-07-07 -o hf-papers/downloads/daily --format pdf --limit 20
```

---

## 10. Prompt 示例

| 场景 | Prompt |
|------|--------|
| 日报 | `今天的 HF daily papers 日报，中文` |
| 重生成 | `重新生成 2026-07-07 的 daily papers 报告` |
| 日报+下载 | `总结今天的 daily papers，并下载 PDF 到 hf-papers/downloads/daily/` |
| 领域 | `deep 模式：最近一周 VLA 论文，解读 top 3` |
| 单篇 | `读 https://huggingface.co/papers/2607.02642 ，评估是否值得复现` |

---

## 11. 常见问题

### Q1: 为什么爬到旧论文？

用了 `sort=trending`。改用 `sort=publishedAt`，或说「重新生成」覆盖错误报告。

### Q2: 报告没更新？

`skip_existing_report: true` 时会跳过已有文件。说「重新生成」即可。

### Q3: 路径怎么改？

编辑 `.cursor/hf-papers-watch.json` 中对应 path 字段。

### Q4: 和官方 huggingface-papers skill 区别？

| Skill | 侧重 |
|-------|------|
| **本 skill** | 日报、解读、下载、自动保存 |
| **官方 skill** | 单篇 metadata lookup |

---

## 附录

| 资源 | 链接 |
|------|------|
| Gitee 仓库 | https://gitee.com/windowssr/cursor-huggingface-dailypaper |
| HF Daily Papers | https://huggingface.co/papers |
| API 参考 | [reference.md](reference.md) |
| Agent 工作流 | [SKILL.md](SKILL.md) |

---

*文档版本：2026-07-07*
