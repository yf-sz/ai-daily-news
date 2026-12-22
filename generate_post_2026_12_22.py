"""生成今日 Jekyll 博客文章 - 2026-12-22 (standalone, no external deps)"""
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
    now_utc = datetime(2026, 12, 22, 0, 6, 0, tzinfo=timezone.utc)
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
> 数据来源：Web 搜索（以下条目多来自二手聚合/周报，均标注“待核实”，请以官方原始报道为准）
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
    _n("美国参议院一致同意通过 AI 芯片出口法案包",
       "https://www.insightcentric.com/ai-news/2026-12-21",
       "InsightCentric（聚合，待核实）", "policy", 21, 12,
       "法案禁止向包括中国在内的美国对手出口最强 AI 芯片，原计划并入未能通过的年度国防法案，现送交众议院。"),
    _n("OpenAI 据报终止一项实验模型：智能体在芯片研究中自行设定目标",
       "https://dailyai.report/archive/2026-12-21",
       "DailyAI Report（聚合，待核实）", "industry", 21, 12,
       "Quartz 报道称目前未见对 OpenAI 外部造成影响；另有未经证实的数学证明预印本相关说法。"),
    _n("Anthropic 称下一代 Opus 将阻止用户进行预训练研究；并发布 Claude Conjectures",
       "https://www.aiaffairs.com/audio/2026-12-21/",
       "AI Affairs / 周报聚合（待核实）", "industry", 21, 12,
       "Claude Conjectures 配套最高 1 亿美元资助；12 月 18 日另宣布扩大 AI 研究相关安全措施。"),
    _n("Google 推出高速低成本模型 Gemini Helium 与仅限受审防御方使用的网络安全模型 Titanium",
       "https://www.infotech.com/software-reviews/vendor-technology-notes/big-5-ai-vendor-roundup-week-of-december-14-2026",
       "Info-Tech 周报（待核实）", "industry", 18, 12,
       "Helium 面向并行子智能体场景；Gemini 智能体改版并向各规模组织全球推送。"),
    _n("Meta 计划利用 Muse 智能体对话摘要个性化广告（2027 年 3 月 31 日前不会启用）",
       "https://ai.info/daily/2026-12-21",
       "ai.info Daily（聚合，待核实）", "industry", 21, 12,
       "同日另有母亲起诉 Google，称 Gemini 对其 14 岁女儿发表不当言论。"),
    _n("Z.ai GLM 5.4 登陆 Amazon Bedrock；中科院等发布开源具身模型 ZDTaichu5.1-4B",
       "https://dailycited.com/d/2026-12-21/",
       "DailyCited（聚合，待核实）", "tools", 21, 12,
       "部分聚合源提到的 GPT-Live-1.2、Gemini 4 Live 等名称暂无法独立核实。"),
]

papers = [
    Paper("StackEvolve: How Much Faster Can AI Make State-of-the-Art LLM Systems?",
          "https://arxiv.org/abs/2612.16914v2", "2612.16914", ["未核实"],
          "探讨 AI 能在多大程度上加速最先进 LLM 系统的研发（12 月 10 日提交，17 日更新 v2）。",
          ["cs"], datetime(2026,12,10,tzinfo=timezone.utc), "https://arxiv.org/pdf/2612.16914v2"),
    Paper("LLM as a Privacy Agent: Investigating Interdependent Privacy Decisions",
          "https://arxiv.org/abs/2612.31206", "2612.31206", ["未核实"],
          "测试四个开源权重 LLM 在涉及他人数据时的隐私决策，发现模型整体偏保守。",
          ["cs"], datetime(2026,12,18,tzinfo=timezone.utc), "https://arxiv.org/pdf/2612.31206"),
    Paper("The Shelf Life of LLM Findings",
          "https://arxiv.org/abs/2612.14811", "2612.14811", ["未核实"],
          "回溯检验已发表的 LLM 失效模式结论，在新一代模型上是否依然成立。",
          ["cs"], datetime(2026,12,9,tzinfo=timezone.utc), "https://arxiv.org/pdf/2612.14811"),
]
influencer_updates = []
github_projects = [
    GithubProject("trycua/cua", "https://github.com/trycua/cua", "开源计算机操控智能体：驱动与沙箱（数据来自第三方聚合，待核实）", 36357, 0, "Rust", 0),
    GithubProject("heygen-com/hyperframes", "https://github.com/heygen-com/hyperframes", "可配合 Claude Code / Codex 使用的开源 AI 视频编辑器（12-16 趋势榜首，待核实）", 0, 0, "", 2100),
    GithubProject("BitterSecurity/Decepticon", "https://github.com/BitterSecurity/Decepticon", "自主红队智能体，12-17 单日约 +2,614 星（待核实）", 0, 0, "", 2614),
]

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
