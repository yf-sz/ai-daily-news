"""生成今日 Jekyll 博客文章 - 2026-12-21 (standalone, no external deps)"""
import os
from datetime import datetime, timezone
from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class NewsItem:
    title: str
    url: str
    source: str
    category: str
    published: Optional[datetime] = None
    summary: str = ""


@dataclass
class Paper:
    title: str
    url: str
    arxiv_id: str
    authors: List[str]
    abstract: str = ""
    categories: List[str] = field(default_factory=list)
    published: Optional[datetime] = None
    pdf_url: Optional[str] = None
    github_url: Optional[str] = None
    stars: Optional[int] = None


@dataclass
class InfluencerUpdate:
    author: str
    platform: str
    content: str
    url: str
    published: Optional[datetime] = None
    likes: Optional[int] = None
    reposts: Optional[int] = None


@dataclass
class GithubProject:
    name: str
    url: str
    description: str = ""
    stars: int = 0
    forks: int = 0
    language: str = ""
    today_stars: int = 0
    topics: List[str] = field(default_factory=list)


CATEGORY_ICONS = {
    "industry": "🏭", "research": "🔬", "newsletter": "📬",
    "tools": "🛠️", "tutorial": "📚", "influencer": "✍️", "general": "📰",
    "policy": "⚖️",
}
CATEGORY_NAMES = {
    "industry": "产业动态", "research": "研究前沿", "newsletter": "社区通讯",
    "tools": "工具生态", "tutorial": "教程分享", "influencer": "大牛博客", "general": "综合资讯",
    "policy": "政策监管",
}


def _fmt(dt, fmt="%Y-%m-%d %H:%M"):
    if dt is None:
        return ""
    return dt.astimezone(timezone.utc).strftime(fmt)


def _news_section(news_items):
    if not news_items:
        return "> 今日暂无最新资讯。\n"
    by_cat = {}
    for item in news_items:
        by_cat.setdefault(item.category, []).append(item)
    parts = []
    for cat, items in by_cat.items():
        icon = CATEGORY_ICONS.get(cat, "📰")
        name = CATEGORY_NAMES.get(cat, cat)
        parts.append(f"\n### {icon} {name}\n")
        for item in items[:6]:
            date_str = _fmt(item.published, "%m-%d %H:%M")
            parts.append(f'- **[{item.title}]({item.url})**  ')
            meta = f"  `{item.source}`"
            if date_str:
                meta += f" · {date_str} UTC"
            parts.append(meta)
            if item.summary:
                summary = item.summary[:160] + "…" if len(item.summary) > 160 else item.summary
                parts.append(f"  {summary}")
            parts.append("")
    return "\n".join(parts)


def _papers_section(papers):
    if not papers:
        return "> 今日暂未收集到经核实的论文。\n"
    parts = []
    for i, p in enumerate(papers[:15], 1):
        authors = ", ".join(p.authors[:3])
        if len(p.authors) > 3:
            authors += f" 等 {len(p.authors)} 人"
        cats = " · ".join(p.categories[:2]) if p.categories else ""
        parts.append(f"**{i}. [{p.title}]({p.url})**")
        meta_parts = [f"👤 {authors}"]
        if cats:
            meta_parts.append(f"📂 `{cats}`")
        if p.published:
            meta_parts.append(f"🗓 {_fmt(p.published, '%Y-%m-%d')}")
        parts.append("  " + " &nbsp;|&nbsp; ".join(meta_parts))
        links = []
        if p.pdf_url:
            links.append(f"[PDF]({p.pdf_url})")
        if p.github_url:
            star_txt = f" ⭐{p.stars}" if p.stars else ""
            links.append(f"[Code]({p.github_url}){star_txt}")
        if links:
            parts.append("  " + " · ".join(links))
        if p.abstract:
            abstract = p.abstract[:280] + "…" if len(p.abstract) > 280 else p.abstract
            parts.append(f"\n  > {abstract}\n")
        else:
            parts.append("")
    return "\n".join(parts)


def _influencers_section(updates):
    if not updates:
        return "> 今日暂未收集到经核实的大牛动态。\n"
    by_platform = {}
    for u in updates:
        by_platform.setdefault(u.platform, []).append(u)
    parts = []
    for platform, items in by_platform.items():
        parts.append(f"\n### {platform}\n")
        for item in items[:8]:
            date_str = _fmt(item.published, "%m-%d %H:%M")
            parts.append(f"**[{item.author}]({item.url})**" + (f" · {date_str} UTC" if date_str else ""))
            if item.content:
                content = item.content[:300] + "…" if len(item.content) > 300 else item.content
                parts.append(f"\n{content}\n")
            if platform == "Twitter/X":
                stats = []
                if item.likes:
                    stats.append(f"❤️ {item.likes:,}")
                if item.reposts:
                    stats.append(f"🔁 {item.reposts:,}")
                if stats:
                    parts.append(" · ".join(stats))
            parts.append("")
    return "\n".join(parts)


def _github_section(projects):
    if not projects:
        return "> 今日暂未收集到经核实的热门项目。\n"
    parts = []
    for i, proj in enumerate(projects[:8], 1):
        lang = f"`{proj.language}`" if proj.language else ""
        today = f" · 今日 **+{proj.today_stars}** ⭐" if proj.today_stars else ""
        parts.append(f"**{i}. [{proj.name}]({proj.url})**")
        parts.append(f"  ⭐ {proj.stars:,} &nbsp;·&nbsp; 🍴 {proj.forks:,} &nbsp;·&nbsp; {lang}{today}")
        if proj.description:
            desc = proj.description[:120] + "…" if len(proj.description) > 120 else proj.description
            parts.append(f"  {desc}")
        parts.append("")
    return "\n".join(parts)


def generate_jekyll_post(news_items, papers, influencer_updates, github_projects):
    now_utc = datetime(2026, 12, 21, 0, 6, 0, tzinfo=timezone.utc)
    date_str = now_utc.strftime("%Y-%m-%d")
    jekyll_date = now_utc.strftime("%Y-%m-%d %H:%M:%S +0000")
    title_date = now_utc.strftime("%Y年%m月%d日")
    filename = f"{date_str}-ai-daily-news.md"

    description = (
        f"今日 AI 速报：{len(news_items)} 条资讯"
        f" · {len(papers)} 篇论文"
        f" · {len(github_projects)} 个热门项目"
    )

    tag_set = {"人工智能", "AI日报", "每日新闻", "AI"}
    for p in papers[:3]:
        for cat in p.categories[:1]:
            tag_set.add(cat.replace("cs.", ""))
    tags_yaml = "\n".join(f'  - "{t}"' for t in sorted(tag_set))

    front_matter = f"""---
layout: post
title: "AI 日报 · {title_date}"
date: {jekyll_date}
categories:
  - "AI日报"
tags:
{tags_yaml}
description: "{description}"
toc: true
---
"""

    news_block = _news_section(news_items)
    papers_block = _papers_section(papers)
    influencers_block = _influencers_section(influencer_updates)
    github_block = _github_section(github_projects)

    body = f"""
> **{description}**
> 数据来源：Web 搜索（今日无 12-20/21 当日专属报道，以下为近几日条目，标注“待核实”，请以原始报道为准）
> 生成时间：{now_utc.strftime("%Y-%m-%d %H:%M UTC")}

---

## 📰 今日 AI 资讯

{news_block}

---

## 📄 最新论文速览

{papers_block}

---

## 🧑‍🔬 大牛动态

{influencers_block}

---

## 🔥 GitHub 热门 AI 项目

{github_block}

---

*本文由 [AI Daily News](https://github.com/yf-sz/ai-daily-news) 自动收集生成，每日定时发布。*
"""

    return filename, front_matter + body


# --- 资讯 ---
def _n(t,u,src,cat,d,h,sm): return NewsItem(title=t,url=u,source=src,category=cat,published=datetime(2026,12,d,h,0,tzinfo=timezone.utc),summary=sm)

news = [
    _n("Google 发布 Gemini Live 1 与 Gemini Live Duplex 1",
       "https://futuretools.io/news?e932b543_page=2",
       "FutureTools（聚合，待核实）", "industry", 16, 12,
       "据 FutureTools 动态，Google 于 12 月 16 日发布两款实时语音/对话模型。"),
    _n("Meta 在印度 iOS 端推出个人智能体 Muse",
       "https://futuretools.io/news?e932b543_page=2",
       "FutureTools（聚合，待核实）", "industry", 15, 12,
       "Meta 于 12 月 15 日在印度 iOS 端上线 Muse 个人智能体。"),
    _n("Veeam 完成对 Securiti AI 的 17.25 亿美元收购",
       "https://aiweekly.co/issues/issue-458-from",
       "AI Weekly（聚合，待核实）", "industry", 16, 12,
       "收购于 12 月 16 日完成，强化数据安全与 AI 治理能力。"),
    _n("Anthropic 呼吁立法要求大型 AI 公司设立独立安全监督机构",
       "https://www.foxnews.com/live-news/ai-news-models-safety-openai-anthropic-12-15-26.amp",
       "Fox News（待核实）", "policy", 15, 12,
       "Sam Altman 同时表示政府应对前沿能力有一定话语权。"),
    _n("Google 据报暂停与 AI 数据合作方 Mercor 的合作，调查其遭遇的网络攻击",
       "https://www.foxnews.com/live-news/ai-news-cyberattacks-anthropic-openai-meta-12-16-26.amp",
       "Fox News（待核实）", "general", 16, 12,
       "据报道这是 Mercor 今年第二次重大安全事件。"),
    _n("MarketingProfs 本周 AI 回顾（12 月 18 日）",
       "https://www.marketingprofs.com/opinions/2026/56502/ai-update-december-18-2026-ai-news-and-views-from-the-past-week",
       "MarketingProfs（待核实）", "newsletter", 18, 12,
       "汇总过去一周 AI 相关新闻与观点，可作延伸阅读。"),
]

papers = []
influencer_updates = []
github_projects = []

if __name__ == "__main__":
    filename, content = generate_jekyll_post(news, papers, influencer_updates, github_projects)
    output_dir = os.environ.get("OUTPUT_DIR", "./reports")
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, filename)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Generated: {output_path}")

    # 尝试发布到博客
    try:
        from pathlib import Path
        from src.blog_publisher import publish_from_env
        from src.collectors.news_collector import NewsItem as SrcNewsItem
        from src.collectors.paper_collector import Paper as SrcPaper
        from src.collectors.influencer_collector import InfluencerUpdate as SrcInfluencer, GithubProject as SrcGithub
        # 类型兼容，直接使用同名字段
        ok = publish_from_env(news, papers, influencer_updates, github_projects)
        if ok:
            print("✅ 已发布到博客")
        else:
            print("⚠️  博客发布跳过（未设置 BLOG_DEPLOY_TOKEN）")
    except Exception as e:
        print(f"⚠️  博客发布模块不可用：{e}")
