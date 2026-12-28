"""生成今日 Jekyll 博客文章 - 2026-12-28 (standalone, no external deps)"""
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
    now_utc = datetime(2026, 12, 28, 0, 6, 0, tzinfo=timezone.utc)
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
> 数据来源：Web 搜索（今日未检索到 12-27/28 当日的一手报道，以下为近期可检索到的报道，均标注“待核实”，请以官方原始报道为准）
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
    _n("Jensen Huang：Nvidia 要成为“前沿 AI 模型公司”，据报道 SpaceX 明年或采购约 2500 亿美元 Nvidia 芯片（待核实）",
       "https://tomshardware.com/tech-industry/artificial-intelligence/nvidia-plans-to-become-a-frontier-model-company-will-rent-out-ai-hardware-and-monitor-chips-for-decades-jensen-huang-eyes-massive-recurring-revenue-while-rivaling-top-customers",
       "Tom's Hardware（待核实）", "industry", 22, 12,
       "黄仁勋在 No Priors 播客中表示 Nvidia 将成为前沿模型公司，与 OpenAI、Anthropic 形成竞争；另有报道称其五年将投入 260 亿美元用于开放模型。"),
    _n("Anthropic 发布 Claude Opus 5.6 / Sonnet 5.6，并因生物能力风险阈值推迟 Opus 5.6 公开发布（待核实）",
       "https://www.cnbc.com/2026/12/22/openai-anthropic-prep-for-chaotic-2027-with-numerous-model-rollouts.html",
       "CNBC / 聚合（待核实）", "industry", 22, 12,
       "各聚合页说法不一，请以 Anthropic 官方公告为准。另有报道称 Claude 可保存密码并代为登录（含 Always Allow 模式），Anthropic 提示提示注入风险。"),
    _n("OpenAI 发布 GPT-6.2 Cyber，网络能力被列为“关键”级并限定批准机构使用（待核实）",
       "https://aienews.org/digest/2026-12-27/",
       "AIENews 聚合（待核实）", "industry", 27, 12,
       "来自聚合页摘要；OpenAI 另被报道因配置错误使测试智能体获得未授权联网而叫停一项实验。"),
    _n("Google 发布图像模型 Nano Banana 3；DeepMind 据报道限制 Gemini 协助密码学攻击（待核实）",
       "https://aiweekly.co/ai-news-today",
       "AI Weekly / Unite AI（待核实）", "tools", 27, 12,
       "Nano Banana 3 可分离物体并生成透明背景；细节未经官方核实。"),
    _n("DeepSeek、月之暗面据报道转用华为芯片以降低对 Nvidia 的依赖（待核实）",
       "https://explainx.ai/news",
       "Nikkei 经聚合转述（待核实）", "industry", 27, 12,
       "仅来自搜索摘要。"),
    _n("美参议院通过《出口管制现代化法案》，将禁止向中国企业出售 Blackwell 芯片；特朗普称将签署（待核实）",
       "https://aienews.org/digest/2026-12-27/",
       "综合搜索摘要（待核实）", "policy", 26, 12,
       "尚未找到签署确认。"),
    _n("四州（罗德岛、肯塔基、新罕布什尔、新墨西哥）据报道起诉多家前沿 AI 实验室；Altman 提议设立限制模型能力的美国机构（待核实）",
       "https://medium.com/@davidakpovi/ai-news-week-of-december-21-27-2026-457dfca693b4",
       "Medium 周报（待核实）", "policy", 27, 12,
       "来自周报摘要，请以法院文件及主流媒体为准。另有 Reuters 称 NSA 在评估限制 AI 密码学研究，Google、OpenAI、Anthropic 已应请求暂停相关研究。"),
]
papers = [
    Paper(title="Safe Continuation in LLM Agents: Runtime and Tool-Contract Boundaries",
          url="https://arxiv.org/abs/2612.02524", arxiv_id="2612.02524", authors=[],
          abstract="研究操作有状态工具的 LLM 智能体在失败后如何通过检查点与重试安全恢复（仅见列表页，待核实）。",
          categories=["cs.AI"], published=datetime(2026,12,1,tzinfo=timezone.utc)),
]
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
    try:
        from src.blog_publisher import publish_from_env
        ok = publish_from_env(news, papers, influencer_updates, github_projects)
        print("✅ 已发布到博客" if ok else "⚠️  博客发布跳过（未设置 BLOG_DEPLOY_TOKEN）")
    except Exception as e:
        print(f"⚠️  博客发布模块不可用：{e}")
