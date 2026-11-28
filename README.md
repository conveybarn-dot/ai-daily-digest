![AI 每日速递](assets/banner.png)

# 🤖 AI 每日速递 | AI Daily Digest

<p align="center">
  <a href="https://github.com/conveybarn-dot/ai-daily-digest/actions/workflows/daily.yml"><img src="https://github.com/conveybarn-dot/ai-daily-digest/actions/workflows/daily.yml/badge.svg" alt="Daily Digest 状态"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-green.svg" alt="开源协议：MIT"></a>
  <img src="https://img.shields.io/badge/python-3.10%2B-blue.svg" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/dependencies-zero-brightgreen.svg" alt="零依赖">
  <img src="https://img.shields.io/badge/API%20keys-none-brightgreen.svg" alt="无需 API Key">
</p>

<p align="center"><b>每天早上读一页，就跟上 AI 的最新动态。无需 API Key，不追踪，只用 RSS。</b></p>

<p align="center">
  <a href="#-这个项目是干什么的">项目介绍</a> ·
  <a href="#-快速开始">快速开始</a> ·
  <a href="#️-用法">用法</a> ·
  <a href="#-简报长什么样">示例输出</a> ·
  <a href="#-数据源">数据源</a> ·
  <a href="#-添加新数据源">添加数据源</a> ·
  <a href="#-参与贡献">参与贡献</a>
</p>

---

## 📖 这个项目是干什么的

**AI 每日速递**每天自动从公开 RSS 源汇总 AI 工具与 AI 新闻，生成一份干净的
Markdown 简报。

它是为不想刷信息流、又想跟上 AI 的人做的：每天早上跑一次，读一页，
今天 AI 圈发生了什么就全知道了。

### ✨ 功能特点

| 功能 | 说明 |
|---|---|
| 📰 **多数据源** | OpenAI 新闻、谷歌 AI 博客、Hugging Face 博客、Hacker News，扩展很容易 |
| 🧹 **自动去重** | 同一条新闻在两个源都出现，只保留一次 |
| 🎯 **只留 AI 内容** | 综合源（如 Hacker News）会按 AI 关键词过滤 |
| 📅 **按天筛选** | 只收最近 N 天的内容（`--days` 参数） |
| 🔑 **零 Key** | 不用任何 API Key，不用注册账号，不用付费服务 |
| 📦 **零依赖** | 只用 Python 3.10+ 标准库 |
| 🤖 **全自动** | GitHub Actions 每天定时生成简报并提交回仓库 |

> **English Summary:** AI Daily Digest fetches the latest AI news and tools
> from public RSS feeds and turns them into one clean Markdown briefing, every
> day, automatically. Zero dependencies, zero API keys.

---

## 🚀 快速开始

```bash
git clone https://github.com/conveybarn-dot/ai-daily-digest.git
cd ai-daily-digest
python3 digest.py
```

就这么简单。今天的简报已经生成在 `digests/YYYY-MM-DD.md`。

> **环境要求：** Python 3.10 或更新版本。什么都不用装——不用 `pip install`，
> 不用虚拟环境。

> **English Summary:** Clone the repo and run `python3 digest.py`. Today's
> briefing is saved to `digests/YYYY-MM-DD.md`. Requires Python 3.10+ only.

---

## 🛠️ 用法

```bash
# 最近 1 天，最多 20 条（默认就是这样）
python3 digest.py

# 最近 3 天，最多 10 条
python3 digest.py --days 3 --limit 10

# 写到指定路径
python3 digest.py --out my-digest.md

# 用自己的数据源列表
python3 digest.py --sources my-sources.json

# 查看全部参数说明
python3 digest.py --help
```

| 参数 | 默认值 | 说明 |
|---|---|---|
| `--days` | `1` | 往前看多少天 |
| `--limit` | `20` | 简报最多收多少条 |
| `--out` | `digests/YYYY-MM-DD.md` | 输出文件路径 |
| `--sources` | `sources.json` | 自定义数据源 JSON 文件路径 |

> **English Summary:** `python3 digest.py` builds today's briefing.
> `--days` sets the look-back window, `--limit` caps the number of items,
> `--out` chooses the output file, `--sources` uses a custom source list.

---

## 📄 简报长什么样

真实输出，来自 `digests/2026-11-28.md`（节选，全文共 7 条）：

```markdown
# 🤖 AI 每日速递 — 2026-11-28

> 共 7 条 AI 新闻与工具，来自 4 个公开 RSS 源。由 ai-daily-digest 生成——
> 无需 API Key、不追踪，只用 RSS。

## 数据源

- OpenAI 新闻
- 谷歌 AI 博客
- Hugging Face 博客
- Hacker News

---

### 1. If AI takes every job who will buy things?

**来源：**Hacker News · **发布时间：**2026-11-28 16:09 UTC

🔗 [阅读全文](https://coryalthoff.com/essays/if-ai-takes-every-job-who-will-buy-things)

### 2. Silently degrading the model's capabilities IS sabotage

**来源：**Hacker News · **发布时间：**2026-11-28 15:55 UTC

🔗 [阅读全文](https://twitter.com/TimSweeneyEpic/status/2126682647862862063)

### 3. Why stop at Emacs? Native apps you or an AI reprogram in Clojure while they run

**来源：**Hacker News · **发布时间：**2026-11-28 14:09 UTC

🔗 [阅读全文](https://github.com/RiccardoSottini/AffrescoUI)
```

每条都链接回原文——本工具只摘标题和简短摘要，绝不全文转载。

> **English Summary:** Each briefing lists the day's AI stories with source,
> publish time and a link to the original article. Titles stay in their
> original language; only the interface is in Chinese.

---

## 📡 数据源

| 数据源 | 英文名 | 地址 | 过滤 |
|---|---|---|---|
| OpenAI 新闻 | OpenAI News | `openai.com/blog/rss.xml` | AI 博客，无需过滤 |
| 谷歌 AI 博客 | Google AI Blog | `blog.google/technology/ai/rss/` | AI 博客，无需过滤 |
| Hugging Face 博客 | Hugging Face Blog | `huggingface.co/blog/feed.xml` | AI 博客，无需过滤 |
| Hacker News | Hacker News | `news.ycombinator.com/rss` | ✅ 只留 AI 关键词相关 |

4 个源都在 2026-11-28 当天实测可用后才加入。`sources.json` 里每个源都有
一个 `filter_keywords` 开关：综合源设为 `true`（按关键词过滤），纯 AI 源
设为 `false`。

> **English Summary:** Four verified RSS feeds: OpenAI News, Google AI Blog,
> Hugging Face Blog, and Hacker News (AI-keyword filtered). Add more in
> `sources.json`.

---

## ➕ 添加新数据源

1. 找到目标网站的 RSS / Atom 地址，先在浏览器里确认能打开。
2. 在 [`sources.json`](sources.json) 里加一行：

```json
{
  "name": "我喜欢的 AI 博客",
  "name_en": "My Favorite AI Blog",
  "url": "https://example.com/feed.xml",
  "filter_keywords": true
}
```

3. 跑 `python3 digest.py`，检查新源的内容是否出现在简报里。
4. 想分享给更多人？提一个 Pull Request 吧——见[参与贡献](#-参与贡献)。

> **English Summary:** Find a working RSS/Atom URL, add one entry to
> `sources.json`, run the tool to verify, then open a pull request.

---

## 🤖 自动运行

[`.github/workflows/daily.yml`](.github/workflows/daily.yml) 通过 GitHub Actions
每天 00:00 UTC 自动生成简报并提交到 [`digests/`](digests/)。也可以在
**Actions** 页面手动触发一次（`workflow_dispatch`）。不需要配置任何密钥。

> **English Summary:** GitHub Actions rebuilds the digest daily at 00:00 UTC
> and commits it. Manual runs are available from the Actions tab. No secrets
> required.

---

## 🧪 测试

```bash
python3 -m unittest discover -s tests -v
```

冒烟测试只用标准库和本地样例数据，不需要联网。

> **English Summary:** Run `python3 -m unittest discover -s tests -v`. The
> smoke tests use only the standard library and local samples — no network.

---

## 🗂️ 项目结构

```
ai-daily-digest/
├── digest.py                  # 整个工具：抓取 → 过滤 → 生成简报
├── sources.json               # 默认 RSS 数据源（中文名 + 英文名）
├── digests/                   # 每天生成的简报（YYYY-MM-DD.md）
├── tests/
│   └── test_smoke.py          # 只用标准库的冒烟测试，不联网
├── .github/workflows/
│   └── daily.yml              # 每天自动运行的 GitHub Actions 配置
├── README.md
└── LICENSE                    # MIT 开源协议
```

> **English Summary:** `digest.py` is the whole tool; `sources.json` holds the
> feeds; `digests/` stores the daily briefings; `.github/workflows/daily.yml`
> schedules the daily run.

---

## 🤝 参与贡献

欢迎一起完善！适合新手的任务：

- 加一个新的 AI RSS 源（先确认地址能打开）
- 改进关键词过滤（`digest.py` 里的 `KEYWORDS`）
- 加一种输出格式（比如 HTML 邮件、OPML 导出）

提 Pull Request 之前请先跑一遍测试：

```bash
python3 -m unittest discover -s tests -v
```

> **English Summary:** Contributions are welcome! Add a new AI RSS source,
> improve the keyword filter, or add an output format. Please run the tests
> before opening a pull request.

---

## 📜 开源协议

[MIT](LICENSE)——免费使用、修改和分享。

> **English Summary:** MIT License — free to use, modify, and share.
