#!/usr/bin/env python3
"""AI 每日速递 (AI Daily Digest) — 从公开 RSS 源抓取 AI 新闻与工具，
生成一份干净的 Markdown 简报。

零第三方依赖，零 API Key。只用 Python 3.10+ 标准库
（urllib、xml、argparse 等）。

用法：
    python3 digest.py                      # 最近 1 天，最多 20 条
    python3 digest.py --days 3 --limit 10
    python3 digest.py --out digests/2026-11-28.md
    python3 digest.py --sources my-sources.json
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

__version__ = "1.0.0"

USER_AGENT = "ai-daily-digest/1.0 (+https://github.com/conveybarn-dot/ai-daily-digest)"
DEFAULT_SOURCES = Path(__file__).with_name("sources.json")
SUMMARY_MAX_LEN = 200

# 关键词：只保留综合源（如 Hacker News）里的 AI 相关内容。
# 短关键词按整词匹配，这样 "ai" 不会误匹配 "said" 或 "again"。
KEYWORDS = [
    "ai", "artificial intelligence", "llm", "large language model",
    "gpt", "chatgpt", "gemini", "claude", "copilot", "mistral", "llama",
    "machine learning", "deep learning", "neural", "transformer",
    "diffusion", "agent", "prompt", "chatbot", "openai", "anthropic",
    "hugging face", "embedding", "fine-tun", "inference", "generative",
    "multimodal", "rag", "mcp", "token", "model", "benchmark",
    "automation", "workflow",
]


@dataclass
class Item:
    title: str
    link: str
    source: str
    published: datetime | None = None
    summary: str = ""


@dataclass
class Source:
    name: str
    url: str
    filter_keywords: bool = False


# ---------------------------------------------------------------- parsing

def _local(tag: str) -> str:
    """Strip an XML namespace from a tag name."""
    return tag.rsplit("}", 1)[-1]


def _find_text(elem: ET.Element, *names: str) -> str:
    for child in elem:
        if _local(child.tag) in names and child.text:
            return child.text.strip()
    return ""


def _find_link(elem: ET.Element) -> str:
    """RSS <link>text</link> or Atom <link href='...' rel='alternate'>."""
    for child in elem:
        if _local(child.tag) == "link":
            href = child.get("href")
            if href:
                return href.strip()
            if child.text:
                return child.text.strip()
    return ""


def parse_date(raw: str) -> datetime | None:
    """Parse an RFC 822 (RSS) or ISO 8601 (Atom) date string."""
    if not raw:
        return None
    raw = raw.strip()
    try:
        dt = parsedate_to_datetime(raw)
        if dt is not None:
            return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except (TypeError, ValueError):
        pass
    try:
        dt = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def clean_text(raw: str) -> str:
    """Strip HTML tags/entities from a feed summary and collapse spaces."""
    text = re.sub(r"<[^>]+>", " ", raw or "")
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def summarize(text: str, limit: int = SUMMARY_MAX_LEN) -> str:
    text = clean_text(text)
    if len(text) <= limit:
        return text
    cut = text[:limit].rsplit(" ", 1)[0] or text[:limit]
    return cut.rstrip(" ,.;:") + "…"


def parse_feed(xml_text: str, source_name: str) -> list[Item]:
    """Parse an RSS 2.0 or Atom feed into a list of Items."""
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return []
    items: list[Item] = []
    for elem in root.iter():
        tag = _local(elem.tag)
        if tag not in ("item", "entry"):
            continue
        title = _find_text(elem, "title")
        link = _find_link(elem)
        summary = _find_text(elem, "description", "summary", "content")
        raw_date = _find_text(elem, "pubDate", "published", "updated")
        if not title or not link:
            continue
        summary = summarize(summary)
        # 有的源（比如 Hacker News）会在 description 里只放一个 "Comments"
        # 链接，那不是摘要，直接丢掉。
        if summary.lower() in ("comments",) or len(summary) < 5:
            summary = ""
        items.append(Item(
            title=clean_text(title),
            link=link,
            source=source_name,
            published=parse_date(raw_date),
            summary=summary,
        ))
    return items


# ------------------------------------------------------------- filtering

def _keyword_hit(text: str) -> bool:
    text = text.lower()
    for kw in KEYWORDS:
        if len(kw) <= 4:
            if re.search(r"\b" + re.escape(kw) + r"\b", text):
                return True
        elif kw in text:
            return True
    return False


def is_ai_related(item: Item) -> bool:
    return _keyword_hit(f"{item.title} {item.summary}")


def normalize_link(link: str) -> str:
    """Normalize a URL for de-duplication (drop fragment & trackers)."""
    link = link.strip().lower().split("#", 1)[0]
    if "?" in link:
        base, query = link.split("?", 1)
        params = [p for p in query.split("&")
                  if not p.startswith(("utm_", "fbclid=", "gclid="))]
        link = base + ("?" + "&".join(params) if params else "")
    return link.rstrip("/")


def dedupe(items: list[Item]) -> list[Item]:
    seen: set[str] = set()
    out: list[Item] = []
    for item in items:
        key = normalize_link(item.link)
        if key in seen:
            continue
        seen.add(key)
        out.append(item)
    return out


# -------------------------------------------------------------- fetching

def fetch_source(source: Source, timeout: int = 20) -> list[Item]:
    req = urllib.request.Request(source.url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        print(f"提醒：抓取失败 {source.name}（{source.url}）：{exc}",
              file=sys.stderr)
        return []
    items = parse_feed(raw, source.name)
    if source.filter_keywords:
        items = [it for it in items if is_ai_related(it)]
    return items


def load_sources(path: Path | None) -> list[Source]:
    cfg_path = path or DEFAULT_SOURCES
    with open(cfg_path, encoding="utf-8") as fh:
        data = json.load(fh)
    sources = []
    for entry in data["sources"]:
        sources.append(Source(
            name=entry["name"],
            url=entry["url"],
            filter_keywords=bool(entry.get("filter_keywords", False)),
        ))
    return sources


# -------------------------------------------------------------- rendering

def render_markdown(items: list[Item], day: datetime, sources: list[Source]) -> str:
    """渲染简报：中文界面 + 英文原文标题（标题是原文标题，不翻译）。"""
    lines = [
        f"# 🤖 AI 每日速递 — {day.strftime('%Y-%m-%d')}",
        "",
        f"> 共 {len(items)} 条 AI 新闻与工具，来自 "
        f"{len(sources)} 个公开 RSS 源。"
        "由 [ai-daily-digest](https://github.com/conveybarn-dot/ai-daily-digest) 生成——"
        "无需 API Key、不追踪，只用 RSS。",
        "",
        "## 数据源",
        "",
    ]
    for src in sources:
        lines.append(f"- {src.name}")
    lines += ["", "---", ""]
    if not items:
        lines += ["今天没有找到 AI 相关内容。可以试试 `--days 3` 往前多看几天。", ""]
    for i, item in enumerate(items, 1):
        date = item.published.strftime("%Y-%m-%d %H:%M UTC") if item.published else "时间未知"
        lines.append(f"### {i}. {item.title}")
        lines.append("")
        lines.append(f"**来源：**{item.source} · **发布时间：**{date}")
        lines.append("")
        if item.summary:
            lines.append(item.summary)
            lines.append("")
        lines.append(f"🔗 [阅读全文]({item.link})")
        lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(f"_由 ai-daily-digest 于 {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')} 生成。_")
    lines.append("")
    return "\n".join(lines)


# ------------------------------------------------------------------- main

def build_digest(days: int, limit: int, sources: list[Source]) -> tuple[list[Item], datetime]:
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    today = datetime.now(timezone.utc)
    all_items: list[Item] = []
    for source in sources:
        fetched = fetch_source(source)
        print(f"  {source.name}：{len(fetched)} 条", file=sys.stderr)
        all_items.extend(fetched)
    fresh = [it for it in all_items
             if it.published is None or it.published >= cutoff]
    fresh = dedupe(fresh)
    fresh.sort(key=lambda it: it.published or datetime.min.replace(tzinfo=timezone.utc),
               reverse=True)
    return fresh[:limit], today


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="从公开 RSS 源抓取 AI 新闻与工具，生成一份 Markdown 简报。")
    parser.add_argument("--days", type=int, default=1,
                        help="往前看多少天（默认：1）")
    parser.add_argument("--limit", type=int, default=20,
                        help="简报最多收多少条（默认：20）")
    parser.add_argument("--out", type=str, default=None,
                        help="输出文件路径（默认：digests/YYYY-MM-DD.md）")
    parser.add_argument("--sources", type=str, default=None,
                        help="自定义数据源 JSON 文件路径")
    args = parser.parse_args(argv)

    if args.days < 1:
        parser.error("--days must be at least 1")
    if args.limit < 1:
        parser.error("--limit must be at least 1")

    sources = load_sources(Path(args.sources) if args.sources else None)
    print(f"正在抓取 {len(sources)} 个数据源（最近 {args.days} 天）…",
          file=sys.stderr)
    items, today = build_digest(args.days, args.limit, sources)

    out_path = Path(args.out) if args.out else Path("digests") / f"{today.strftime('%Y-%m-%d')}.md"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(render_markdown(items, today, sources), encoding="utf-8")

    print(f"完成：{len(items)} 条 → {out_path}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
