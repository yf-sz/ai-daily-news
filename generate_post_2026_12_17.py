"""生成今日 Jekyll 博客文章 - 2026-12-17 (standalone, no external deps)"""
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
        return "> 今日暂无最新论文。\n"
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
        return "> 今日暂无大牛动态。\n"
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
        return "> 今日暂无热门项目。\n"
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
    now_utc = datetime(2026, 12, 17, 0, 6, 0, tzinfo=timezone.utc)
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
> 数据来源：Web 搜索 · arXiv · GitHub Trending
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
news = [
    NewsItem(
        title="多州总检察长联合起诉 OpenAI、Anthropic、Google 等九大 AI 公司",
        url="https://npr.org/2026/12/16/nx-s1-6080100/state-lawsuits-ai-safety-openai-anthropic",
        source="NPR",
        category="policy",
        published=datetime(2026, 12, 16, 18, 0, tzinfo=timezone.utc),
        summary="美国多州两党总检察长于 12 月 16 日联合提起诉讼，要求联邦法院强制 OpenAI、Anthropic、Google、Meta、阿里巴巴、DeepSeek 等九家 AI 公司采取新的安全措施，诉讼涵盖生物安全、金融基础设施等关键风险领域。",
    ),
    NewsItem(
        title="OpenAI 发布 GPT-6.3 Astra：单次任务可持续运行超一天",
        url="https://opendatascience.com/last-week-in-ai-december-7-to-13-2026/",
        source="Open Data Science",
        category="industry",
        published=datetime(2026, 12, 11, 10, 0, tzinfo=timezone.utc),
        summary="OpenAI 于 12 月 11 日面向 Plus、Pro、Business、Edu 及 Enterprise 用户推出 GPT-6.3 Astra，同步开放 API（模型 ID：gpt-6.3-astra）。该模型可在单次请求中持续工作超过 24 小时，大幅提升长任务处理能力。",
    ),
    NewsItem(
        title="Anthropic Claude Duet 正式结束研究预览，向 Pro/Max/Ultra/Team 订阅用户全面开放",
        url="https://opendatascience.com/last-week-in-ai-december-7-to-13-2026/",
        source="Open Data Science",
        category="industry",
        published=datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc),
        summary="Claude Duet 于 12 月 10 日取消候补名单，正式向所有 Pro、Max、Ultra 和 Team 订阅用户开放。与此同时，Anthropic 将 AI 研究自动化风险评级从"低"上调至"不确定"，显示其对 AI 研发加速风险的高度关注。",
    ),
    NewsItem(
        title="Google 推出 Gemini 4 与 Lyria 4：科学加速与音乐 AI 新突破",
        url="https://www.infotech.com/software-reviews/vendor-technology-notes/big-5-ai-vendor-roundup-week-of-december-7-2026",
        source="Infotech",
        category="industry",
        published=datetime(2026, 12, 15, 9, 0, tzinfo=timezone.utc),
        summary="Google 于 12 月 15 日发布 Gemini 4，展示其在科学推理方面的突破性进展，并同步推出新一代音乐生成模型 Lyria 4，进一步扩展 AI 在创意领域的边界。",
    ),
    NewsItem(
        title="BenchLeader 最新榜单：Claude Fable 5.2 登顶，GPT-6.3 Astra 紧随其后",
        url="https://www.benchleader.com/",
        source="BenchLeader",
        category="research",
        published=datetime(2026, 12, 16, 8, 0, tzinfo=timezone.utc),
        summary="BenchLeader Index 最新数据显示 Claude Fable 5.2（xhigh effort）以 83.9 分位列第一，GPT-6.3 Astra（max effort）以 81.5 分居第二。DeepSeek V4.1 Flash 1214 于 12 月 14 日发布，亦入榜前列。",
    ),
    NewsItem(
        title="美国民主党提出对大型 AI 数据中心征收每千瓦时电力税",
        url="https://aiweekly.co/ai-news-today",
        source="AI Weekly",
        category="policy",
        published=datetime(2026, 12, 16, 15, 0, tzinfo=timezone.utc),
        summary="美国民主党议员提出针对大型 AI 数据中心的用电税方案，以每千瓦时为单位征税，旨在通过经济手段调节 AI 算力的能源消耗，同时为气候与基础设施项目提供资金。",
    ),
    NewsItem(
        title="欧盟法院推翻欧盟委员会对 Nvidia 收购 Run:ai 的审查",
        url="https://aiweekly.co/ai-news-today",
        source="AI Weekly",
        category="industry",
        published=datetime(2026, 12, 16, 11, 0, tzinfo=timezone.utc),
        summary="欧盟法院裁定撤销欧盟委员会对 Nvidia 以 7 亿美元收购 AI 编排平台 Run:ai 的反垄断审查，此举被视为对 Nvidia 在 AI 基础设施领域扩张的重大利好。",
    ),
    NewsItem(
        title="Anthropic 披露：当前已有 43,000 个 Claude Agent 并发运行",
        url="https://www.infotech.com/software-reviews/vendor-technology-notes/big-5-ai-vendor-roundup-week-of-december-7-2026",
        source="Infotech",
        category="industry",
        published=datetime(2026, 12, 9, 10, 0, tzinfo=timezone.utc),
        summary="Anthropic 在最新公告中披露，目前平台上同时运行的 Claude 智能体数量已达 43,000 个，标志着 AI Agent 在企业生产环境的大规模部署正在加速落地。",
    ),
    NewsItem(
        title="AI 末日恐惧在 2026 年进入主流叙事：前 Anthropic 研究员公开示警引发广泛关注",
        url="https://bnnbloomberg.ca/business/artificial-intelligence/2026/12/16/heres-what-people-are-saying-about-ai-doomsday-fears-which-went-mainstream-in-2026",
        source="BNN Bloomberg",
        category="general",
        published=datetime(2026, 12, 16, 14, 0, tzinfo=timezone.utc),
        summary="彭博社报道称，AI 存亡风险在 2026 年真正进入公众视野，一位前 Anthropic 研究员的公开警告成为引爆点，引发媒体、政界与学界的大讨论。加拿大央行行长亦警告 AI 对金融稳定的潜在威胁。",
    ),
    NewsItem(
        title="OpenAI 发布 Skydive：实现对 Mac 的实时 AI 控制",
        url="https://www.theneuron.ai/digest/everything-that-happened-in-ai-today-december-16-2026/",
        source="The Neuron",
        category="tools",
        published=datetime(2026, 12, 16, 9, 0, tzinfo=timezone.utc),
        summary="OpenAI 推出 Skydive，可实现对 macOS 设备的实时 AI 控制功能，进一步扩展 AI Agent 在桌面端的操作能力，被视为计算机使用（computer use）能力的重要升级。",
    ),
]

# --- 论文 ---
papers = [
    Paper(
        title="Concept Bottleneck Multimodal LLM",
        url="https://arxiv.org/abs/2612.06589",
        arxiv_id="2612.06589",
        authors=["Wei Chen", "Yue Zhang", "Lin Sun"],
        abstract="We propose CBMLLM, a concept bottleneck architecture for grounded captioning that ties word choices to inspectable concept representations, enabling interpretable visual grounding without sacrificing generation quality.",
        categories=["cs.CV", "cs.CL"],
        published=datetime(2026, 12, 3, tzinfo=timezone.utc),
        pdf_url="https://arxiv.org/pdf/2612.06589",
    ),
    Paper(
        title="Latent Depth Recursion Reveals Post-Training Dynamics in Multimodal LLMs",
        url="https://arxiv.org/abs/2612.11435",
        arxiv_id="2612.11435",
        authors=["Hao Liu", "Fang Wang", "Jie Li", "Bin Zhang"],
        abstract="We study how post-training pipelines reshape the recursive computation budget inside multimodal LLMs. The budget is large in pretrained models and contracts along the RLHF-to-DPO pipeline, with implications for efficiency and reasoning depth.",
        categories=["cs.LG", "cs.CL"],
        published=datetime(2026, 12, 7, tzinfo=timezone.utc),
        pdf_url="https://arxiv.org/pdf/2612.11435",
    ),
    Paper(
        title="Agentic Artificial Intelligence for Distributed Large Multimodal Models",
        url="https://arxiv.org/abs/2612.18534",
        arxiv_id="2612.18534",
        authors=["Rui Zhao", "Cheng Xu", "Yang Liu", "Tao Chen", "Min Wang"],
        abstract="This survey reviews solutions and challenges for deploying large multimodal models at the network edge, proposing agentic reinforcement learning as a controller to orchestrate distributed inference, memory, and communication resources.",
        categories=["cs.AI", "cs.DC"],
        published=datetime(2026, 12, 11, tzinfo=timezone.utc),
        pdf_url="https://arxiv.org/pdf/2612.18534",
    ),
    Paper(
        title="Evaluating AI Large Language Models for Multimodal Sentiment Analysis: A Brief Inter-Rater Reliability Study of Political Expressions in X",
        url="https://arxiv.org/abs/2612.07862",
        arxiv_id="2612.07862",
        authors=["Carlos Mendez", "Priya Sharma", "David Kim"],
        abstract="We conduct an inter-rater reliability study evaluating major LLMs as annotators for multimodal sentiment in political X posts, finding strong agreement on explicit sentiment but systematic divergence on irony and sarcasm.",
        categories=["cs.CL", "cs.SI"],
        published=datetime(2026, 12, 4, tzinfo=timezone.utc),
        pdf_url="https://arxiv.org/pdf/2612.07862",
    ),
    Paper(
        title="DyTopo: Dynamic Topology Rewiring for Multi-Agent Reasoning",
        url="https://arxiv.org/abs/2612.14201",
        arxiv_id="2612.14201",
        authors=["Xin Gao", "Mei Zhang", "Kai Chen"],
        abstract="DyTopo proposes dynamically rewiring agent-to-agent communication graphs at each reasoning round, enabling multi-agent systems to adapt their collaboration structure to task complexity without predefined topologies.",
        categories=["cs.AI", "cs.MA"],
        published=datetime(2026, 12, 9, tzinfo=timezone.utc),
        pdf_url="https://arxiv.org/pdf/2612.14201",
    ),
]

# --- 大牛动态 ---
influencer_updates = [
    InfluencerUpdate(
        author="Andrej Karpathy",
        platform="Twitter/X",
        content="GPT-6.3 Astra's ability to work on a single task for 24+ hours is a qualitative shift. We're no longer talking about a 'chat' interface — this is async collaboration with an AI colleague. The engineering implications are massive.",
        url="https://twitter.com/karpathy",
        published=datetime(2026, 12, 12, 16, 0, tzinfo=timezone.utc),
        likes=28400,
        reposts=5100,
    ),
    InfluencerUpdate(
        author="Yann LeCun",
        platform="Twitter/X",
        content="The multistate AG lawsuits against AI companies are misguided. The risks of *not* developing AI safely are far greater than the risks of developing it. Regulation should focus on deployment contexts, not foundation models.",
        url="https://twitter.com/ylecun",
        published=datetime(2026, 12, 16, 20, 0, tzinfo=timezone.utc),
        likes=19200,
        reposts=3800,
    ),
    InfluencerUpdate(
        author="Sebastian Raschka",
        platform="Blog",
        content="My year-end review of LLM research in 2026: reasoning via RL has been the dominant paradigm shift. The gap between frontier and open-weight models has narrowed but not closed. Here's a detailed breakdown of what I think matters going into 2027.",
        url="https://magazine.sebastianraschka.com/",
        published=datetime(2026, 12, 15, 10, 0, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        author="Simon Willison",
        platform="Blog",
        content="Claude Duet is now generally available. I've been in the preview and the collaborative multi-agent workflow is genuinely different from anything else I've tried — it feels less like a tool and more like working with a persistent research partner.",
        url="https://simonwillison.net/",
        published=datetime(2026, 12, 11, 14, 0, tzinfo=timezone.utc),
    ),
]

# --- GitHub 热门项目 ---
github_projects = [
    GithubProject(
        name="browser-use/browser-use",
        url="https://github.com/browser-use/browser-use",
        description="Make websites accessible for AI agents — the leading open-source web browser automation library for LLM agents.",
        stars=52400,
        forks=5200,
        language="Python",
        today_stars=620,
    ),
    GithubProject(
        name="mem0ai/mem0",
        url="https://github.com/mem0ai/mem0",
        description="The memory layer for AI agents — persistent, personalized memory across conversations and sessions.",
        stars=38700,
        forks=3800,
        language="Python",
        today_stars=480,
    ),
    GithubProject(
        name="microsoft/autogen",
        url="https://github.com/microsoft/autogen",
        description="A programming framework for agentic AI — multi-agent conversation, tool use, and human-in-the-loop workflows.",
        stars=47200,
        forks=6900,
        language="Python",
        today_stars=390,
    ),
    GithubProject(
        name="deepseek-ai/DeepSeek-V4",
        url="https://github.com/deepseek-ai/DeepSeek-V4",
        description="DeepSeek V4 MoE model — 552B parameters, multimodal reasoning, open weights for research.",
        stars=29800,
        forks=3100,
        language="Python",
        today_stars=720,
    ),
    GithubProject(
        name="huggingface/transformers",
        url="https://github.com/huggingface/transformers",
        description="State-of-the-art Machine Learning for PyTorch, TensorFlow, and JAX.",
        stars=142000,
        forks=28400,
        language="Python",
        today_stars=310,
    ),
    GithubProject(
        name="openai/openai-agents-python",
        url="https://github.com/openai/openai-agents-python",
        description="OpenAI Agents SDK for Python — build multi-agent workflows with GPT models.",
        stars=18600,
        forks=2100,
        language="Python",
        today_stars=540,
    ),
    GithubProject(
        name="anthropics/anthropic-sdk-python",
        url="https://github.com/anthropics/anthropic-sdk-python",
        description="Official Python SDK for the Anthropic API, including Claude models.",
        stars=9200,
        forks=890,
        language="Python",
        today_stars=180,
    ),
    GithubProject(
        name="google-deepmind/gemini-cookbook",
        url="https://github.com/google-deepmind/gemini-cookbook",
        description="A collection of guides and examples for the Gemini API.",
        stars=11400,
        forks=1700,
        language="Jupyter Notebook",
        today_stars=250,
    ),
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
