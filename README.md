# Hugging Face Daily Papers Skill — 使用文档

Cursor Agent Skill，用于从 [Hugging Face Daily Papers](https://huggingface.co/papers) 自动拉取论文、生成日报，以及按领域/关键词做深度解读。

## 从 Gitee 安装（推荐）

```bash
# 克隆到 Cursor 个人 skills 目录（所有项目可用）
git clone https://gitee.com/<你的用户名>/huggingface-daily-papers.git ~/.cursor/skills/huggingface-daily-papers

# Windows PowerShell
git clone https://gitee.com/<你的用户名>/huggingface-daily-papers.git "$env:USERPROFILE\.cursor\skills\huggingface-daily-papers"
```

克隆后重启 Cursor 或新开 Agent 对话即可使用。更新 skill：

```bash
cd ~/.cursor/skills/huggingface-daily-papers && git pull
```

---

## 目录

1. [功能概览](#1-功能概览)
2. [安装与目录结构](#2-安装与目录结构)
3. [在 Cursor 中如何使用](#3-在-cursor-中如何使用)
4. [功能一：Daily Paper 日报](#4-功能一daily-paper-日报)
5. [功能二：领域 / 关键词深度解读](#5-功能二领域--关键词深度解读)
6. [功能三：单篇论文解读](#6-功能三单篇论文解读)
7. [长期关注配置（Watch）](#7-长期关注配置watch)
8. [命令行脚本参考](#8-命令行脚本参考)
9. [报告输出说明](#9-报告输出说明)
10. [Prompt 示例库](#10-prompt-示例库)
11. [常见问题](#11-常见问题)
12. [进阶：自动化与集成](#12-进阶自动化与集成)

---

## 1. 功能概览

| 能力 | 说明 | 典型耗时 |
|------|------|----------|
| **Daily 日报** | 拉取当日 trending 论文，按主题聚类，输出结构化 digest | 1–3 分钟 |
| **领域追踪** | 按关键词/领域搜索 + 近期 daily 补充，输出综述或深度报告 | 3–10 分钟 |
| **单篇解读** | 给定 HF/arXiv 链接或 ID，拉 metadata + 全文做详细分析 | 2–5 分钟 |

数据来源均为 Hugging Face 公开 API，**读取论文不需要 HF Token**。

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
    └── fetch_papers.py   # 数据抓取脚本（Python 3，无第三方依赖）
```

### 2.3 环境要求

| 依赖 | 要求 |
|------|------|
| Cursor | 支持 Agent Skills 的版本 |
| Python | 3.9+（仅命令行脚本需要） |
| 网络 | 能访问 `huggingface.co` |
| HF Token | 不需要（只读论文） |

### 2.4 验证安装

在终端运行：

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

Skill 配置了描述关键词，当你在对话中提到以下内容时，Agent 会自动加载本 skill：

- daily paper / daily papers / 论文日报
- paper digest / research roundup / arXiv 趋势
- 关注某领域 / 搜索关键词 / 详细解读论文
- LLM、VLA、diffusion、RAG、robotics 等领域的论文分析

### 3.2 手动引用

若 Agent 未自动识别，可在对话中明确说明：

```
使用 huggingface-daily-papers skill，帮我总结今天的 daily papers
```

或在 Cursor 设置 → Rules / Skills 中确认 personal skills 路径包含 `~/.cursor/skills/`。

### 3.3 使用 Agent 模式

本 skill 需要 Agent **执行脚本或 curl 拉取真实数据**，请使用 **Agent 模式**（非 Ask 只读模式），以便 Agent 有 shell 权限。

---

## 4. 功能一：Daily Paper 日报

### 4.1 做什么

1. 从 HF API 拉取指定日期的 Daily Papers（默认按 trending 排序）
2. 将 30–50 篇论文按主题聚类（如 LLM、VLA、Diffusion、RAG、Safety 等）
3. 对重点论文写 2–4 句摘要（问题 → 方法 → 结果 → 意义）
4. 提炼当日研究趋势，输出完整 digest 报告

### 4.2 基础用法

**最简单：**

```
帮我总结今天的 Hugging Face daily papers
```

**指定日期：**

```
总结 2026-07-05 的 daily papers，按 trending 排序
```

**带兴趣过滤：**

```
总结今天的 daily papers，但我只关心 VLA、robotics 和 world models，
匹配的论文放在报告最前面详细写，其他的简要列出即可
```

**保存到文件：**

```
生成今天的 daily papers 报告，保存到 reports/daily-papers/2026-07-06.md
```

### 4.3 报告结构

Agent 会按以下模板输出（可在对话中要求调整）：

```markdown
# Daily Papers Digest — 2026-07-06

> Source: Hugging Face Daily Papers · 42 papers reviewed

## Executive summary
（3–5 句话概括当日主线）

## Matches your interests
（若你指定了关注领域，此处优先展示）

| Paper | Theme | Upvotes | One-line takeaway |
|-------|-------|---------|-------------------|

## By theme

### LLM Reasoning
**Paper Title** · [2606.29526](url) · ↑33
- **Problem:** ...
- **Approach:** ...
- **Results:** ...
- **Why care:** ...

## Trend signals
- （跨论文的趋势观察）

## Worth a deeper read
1. ...
```

### 4.4 输出形式

| 场景 | 推荐输出 |
|------|----------|
| 快速浏览（<10 篇重点） | 对话内 Markdown |
| 完整日报（20+ 篇） | Canvas 可视化报告（表格 + 分主题卡片） |
| 需要存档 | 保存为项目内 `.md` 文件 |

---

## 5. 功能二：领域 / 关键词深度解读

### 5.1 做什么

1. 用 `/api/papers/search` 做语义搜索
2. 补充拉取本周/本月的 daily papers，避免遗漏热门新稿
3. 去重、排序、筛选 2–10 篇候选
4. 对重点论文拉取 metadata + 全文 markdown
5. 输出超越摘要的深度解读（方法直觉、实验证据、局限性、实践价值）

### 5.2 两种深度

| 模式 | 说明 | 适合场景 |
|------|------|----------|
| **overview** | 5–10 篇，每篇一段综述 | 快速了解某领域近况 |
| **deep** | 2–5 篇，完整结构化 breakdown | 准备复现、写 related work、选题 |

在 prompt 中指定即可：

```
overview 模式：最近一周 diffusion transformer 相关论文综述
```

```
deep 模式：深度解读最近 trending 的 VLA 论文，重点看 3 篇
```

### 5.3 基础用法

**按关键词搜索：**

```
搜索 Hugging Face 上与 "vision language action" 相关的论文，
解读最近最热门的 5 篇，用中文
```

**按领域追踪：**

```
帮我做一份 embodied AI / robotics 领域的 weekly research deep dive
```

**对比分析：**

```
对比最近几篇 LLM reinforcement learning 的 daily papers，
分析它们的方法差异和共同趋势
```

### 5.4 深度报告结构

```markdown
# Research Deep Dive — VLA / Embodied AI

> Scope: vision language action · 最近 7 天 · 28 篇检索，3 篇深度分析

## Overview
（该领域当前在发生什么）

## Key papers

### 1. [VLA-Corrector: ...](url) (`2607.01804`)
**Authors:** ... · **Upvotes:** 17

#### TL;DR
#### Problem & motivation
#### Method
#### Experiments & results
#### Strengths
#### Limitations & risks
#### Relation to your interests

## Comparative lens
| Paper | Core idea | Best for | Gap |

## Recommended reading order
## Suggested follow-ups
```

---

## 6. 功能三：单篇论文解读

直接粘贴链接或 ID，Agent 会自动解析并深度解读。

### 6.1 支持的输入格式

| 输入 | 解析结果 |
|------|----------|
| `https://huggingface.co/papers/2606.29526` | `2606.29526` |
| `https://arxiv.org/abs/2606.29526` | `2606.29526` |
| `2606.29526` | `2606.29526` |
| `2606.29526v1` | `2606.29526v1` |

### 6.2 示例

```
详细解读这篇论文：https://huggingface.co/papers/2606.29526
重点讲方法创新和实验是否站得住脚
```

```
这篇 OrbitQuant 论文的核心贡献是什么？有没有开源代码或模型？
https://huggingface.co/papers/2607.02461
```

### 6.3 内容获取顺序

Agent 按以下链路获取内容，确保解读有据可依：

1. `GET /api/papers/{id}` — 元数据、摘要、AI summary、链接
2. `GET /papers/{id}.md` — 全文 markdown（基于 arXiv HTML）
3. 若 markdown 不可用 → 回退到 `arxiv.org/abs/{id}` 摘要
4. 查询关联 models / datasets / spaces

---

## 7. 长期关注配置（Watch）

若你经常追踪相同领域，可在**当前项目**根目录创建配置文件，Agent 后续会自动读取。

### 7.1 配置文件路径

```
{你的项目}/.cursor/hf-papers-watch.json
```

### 7.2 配置示例

```json
{
  "keywords": [
    "VLA",
    "vision language action",
    "embodied AI",
    "world models"
  ],
  "themes": [
    "robotics",
    "diffusion"
  ],
  "depth": "overview",
  "language": "zh",
  "report_path": "reports/domain-watch/"
}
```

### 7.3 字段说明

| 字段 | 类型 | 说明 |
|------|------|------|
| `keywords` | string[] | 搜索和过滤用的关键词 |
| `themes` | string[] | 日报聚类时优先突出的主题 |
| `depth` | `"overview"` \| `"deep"` | 默认解读深度 |
| `language` | `"zh"` \| `"en"` | 报告语言（可选） |
| `report_path` | string | 报告默认保存目录（可选） |

### 7.3 配合 Watch 使用

创建配置后，只需说：

```
按我的 watch 配置，生成本周领域报告
```

或：

```
今天的 daily papers，优先突出 watch 里关注的领域
```

---

## 8. 命令行脚本参考

脚本路径：

```
~/.cursor/skills/huggingface-daily-papers/scripts/fetch_papers.py
```

Windows 完整路径：

```
C:\Users\23166\.cursor\skills\huggingface-daily-papers\scripts\fetch_papers.py
```

### 8.1 daily — 拉取 Daily Papers

```bash
# 今日 trending，最多 50 篇
python fetch_papers.py daily --sort trending --limit 50

# 指定日期
python fetch_papers.py daily --date 2026-07-06 --limit 30

# 按 ISO 周
python fetch_papers.py daily --week 2026-W27 --limit 30

# 按月份
python fetch_papers.py daily --month 2026-07 --limit 50

# 按发布时间排序（而非 trending）
python fetch_papers.py daily --date 2026-07-06 --sort publishedAt
```

**输出示例：**

```json
{
  "date": "2026-07-06",
  "count": 30,
  "papers": [
    {
      "id": "2606.29526",
      "title": "The Mirage of Optimizing Training Policies...",
      "authors": [...],
      "summary": "...",
      "upvotes": 33,
      "url": "https://huggingface.co/papers/2606.29526",
      "github_repo": null,
      "project_page": null
    }
  ]
}
```

### 8.2 search — 关键词搜索

```bash
python fetch_papers.py search "embodied AI robot" --limit 20
python fetch_papers.py search "diffusion transformer quantization" --limit 30
```

搜索为 HF 混合语义 + 全文检索，覆盖 title、authors、content。

### 8.3 metadata — 单篇元数据

```bash
python fetch_papers.py metadata 2606.29526
```

返回完整 JSON：作者、摘要、AI summary、GitHub、项目页、upvotes 等。

### 8.4 markdown — 单篇全文

```bash
python fetch_papers.py markdown 2606.29526 > paper.md
```

- 成功：输出 markdown 全文到 stdout
- 失败（404）：stderr 提示 `markdown_not_available`，需回退 arXiv

### 8.5 直接用 curl（备选）

```bash
# Daily papers
curl "https://huggingface.co/api/daily_papers?limit=20&sort=trending&date=2026-07-06"

# Search
curl "https://huggingface.co/api/papers/search?q=vision+language&limit=20"

# Metadata
curl "https://huggingface.co/api/papers/2606.29526"

# Markdown
curl "https://huggingface.co/papers/2606.29526.md"
```

---

## 9. 报告输出与自动保存

### 9.1 自动保存（默认开启）

生成报告后，Agent **会自动保存**为 Markdown 文件，并在对话中告知完整路径。

**路径优先级：**

1. 你在 prompt 里指定的路径（最高优先级）
2. 项目配置 `.cursor/hf-papers-watch.json` 中的 `report_path`
3. 默认 `{项目根目录}/reports/daily-papers/{YYYY-MM-DD}.md`

**示例 prompt：**

```
总结今天的 daily papers，保存到 docs/research/daily/2026-07-06.md
```

```
总结今天的 daily papers
（未指定路径 → 自动保存到 reports/daily-papers/2026-07-06.md）
```

### 9.2 配置文件

在项目根目录创建 `.cursor/hf-papers-watch.json`：

```json
{
  "keywords": ["VLA", "embodied AI"],
  "themes": ["robotics"],
  "depth": "overview",
  "language": "zh",
  "report_path": "reports/daily-papers",
  "save_reports": true
}
```

| 字段 | 说明 |
|------|------|
| `report_path` | 日报保存目录（相对项目根目录） |
| `save_reports` | `true` 自动保存；`false` 仅输出到对话 |
| `language` | 报告语言偏好 |

### 9.3 推荐目录结构

```
reports/
├── daily-papers/
│   ├── 2026-07-05.md
│   └── 2026-07-06.md
└── domain-watch/
    ├── 2026-W27-vla-robotics.md
    └── 2026-07-diffusion.md
```

### 9.4 语言

Agent 默认**跟随你的对话语言**。中文提问 → 中文报告；英文提问 → 英文报告。可在 prompt 中强制指定：

```
用中文写报告
```

### 9.5 质量原则

Skill 要求 Agent：

- 所有结论必须来自真实 API 数据，不编造论文或结果
- 每篇论文附带 HF 链接
- 明确区分「论文原文说法」和「Agent 推断」
- 实验证据不足时会主动说明

---

## 10. Prompt 示例库

### 日报类

```
今天的 HF daily papers 日报，中文，保存到 reports/daily-papers/
```

```
对比今天和昨天的 daily papers，有哪些新主题出现？
```

```
本周 daily papers 里，哪些论文 upvote 最高？为什么？
```

### 领域类

```
deep 模式：最近 2 周 graph RAG 相关论文，重点解读 3 篇方法最新的
```

```
我在做 VLA 机器人，帮我找 HF 上最近的相关论文并推荐阅读顺序
```

```
diffusion + quantization 方向，overview 模式，英文报告
```

### 单篇类

```
读 https://huggingface.co/papers/2607.01804 ，评估是否值得复现
```

```
这篇论文和 RT-2 / OpenVLA 相比创新点在哪？
```

### 组合类

```
先出今日 daily digest，再对我 watch 配置里的关键词做 deep dive
```

```
生成日报，并把 "Matches your interests" 里的前 2 篇展开成 deep 解读
```

---

## 11. 常见问题

### Q1: Agent 没有自动使用这个 skill？

**排查：**
1. 确认 skill 在 `~/.cursor/skills/huggingface-daily-papers/SKILL.md`
2. 使用 Agent 模式（非 Ask）
3. 在 prompt 中显式写「使用 huggingface-daily-papers skill」

### Q2: 网络报错 / 连接超时？

**原因：** 无法访问 `huggingface.co`（防火墙、代理、地区网络）。

**解决：**
- 检查代理设置，确保终端能 curl 通 HF
- 在 Cursor 终端手动跑验证命令（见 2.4 节）
- 若公司网络限制，换网络或配置 HTTP 代理

### Q3: markdown 拉取失败？

部分 arXiv 论文没有 HTML 版本，HF 的 `.md` 端点会 404。Agent 会自动回退到摘要 + arXiv 页面，解读深度会相应降低。可在 prompt 中说明：

```
如果全文不可用，基于摘要解读，并标注信息来源有限
```

### Q4: 今天的 daily papers 为空？

HF Daily Papers 按 UTC 更新，北京时间早上可能尚未收录「今天」的条目。可尝试：

```
拉取最近 trending 的 daily papers（不限日期）
```

或指定前一天：

```
总结 2026-07-05 的 daily papers
```

### Q5: 和 huggingface-papers 内置 skill 的区别？

| Skill | 侧重 |
|-------|------|
| **huggingface-daily-papers**（本 skill） | 批量日报、领域追踪、结构化 research report |
| **huggingface-papers**（HF 官方） | 单篇论文 lookup、metadata、claim 等 API 操作 |

两者可互补；本 skill 在批量分析和报告生成上更完整。

### Q6: 需要 Hugging Face Token 吗？

**不需要。** 读取 daily papers、搜索、metadata、markdown 均为公开 API。

Token 仅在你需要提交论文、claim 作者等写操作时才需要。

### Q7: 报告太长，能否只要精简版？

```
只要 executive summary + 每主题 1 篇代表论文，总共不超过 500 字
```

```
daily digest 精简版：top 10 by upvotes，每条一句话
```

---

## 12. 进阶：自动化与集成

### 12.1 定时日报（Cursor Automations / Hooks）

若希望每天固定时间生成报告，可配合 Cursor Automations 或 Hooks：

1. 定时触发 Agent
2. Prompt 固定为：`生成今日 daily papers 报告，保存到 reports/daily-papers/{date}.md`
3. 若有 watch 配置，附加：`优先突出 watch 中的 keywords`

（如需帮助配置 automation，可在对话中说明你的定时需求。）

### 12.2 与项目工作流结合

**写 Related Work 前：**

```
搜索 "your topic" 相关论文，deep 模式，输出适合写 related work 的段落草稿
```

**选题调研：**

```
最近一个月 daily papers 里，哪些方向论文数量在增加但竞争还不激烈？
```

**复现前评估：**

```
这篇论文有开源 code/model 吗？实验 setting 现实吗？https://huggingface.co/papers/xxx
```

### 12.3 自定义报告模板

你可以在 prompt 中提供自己的模板，Agent 会按模板填充：

```
按以下模板输出 daily digest：
1. 一句话总结
2. 表格：标题 | 领域 | upvotes | 链接
3. 我只关心的领域单独一节
4. 不要 trend signals 章节
```

---

## 附录：相关链接

| 资源 | URL |
|------|-----|
| HF Daily Papers 网页 | https://huggingface.co/papers |
| Daily Papers API | https://huggingface.co/api/daily_papers |
| Paper Search API | https://huggingface.co/api/papers/search |
| Skill API 参考 | [reference.md](reference.md) |
| Agent 工作流定义 | [SKILL.md](SKILL.md) |

---

*文档版本：2026-07-06 · 对应 skill：`huggingface-daily-papers`*
