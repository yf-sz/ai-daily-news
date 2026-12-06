"""生成今日 Jekyll 博客文章 - 2026-12-06 (standalone, no external deps)"""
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
    now_utc = datetime(2026, 12, 6, 0, 5, 0, tzinfo=timezone.utc)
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
> 数据来源：RSS · arXiv · Papers With Code · GitHub Trending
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
        'OpenAI 年化收入约 500 亿美元，较内部目标低 20%，AI 概念股全线暴跌',
        'https://finance.yahoo.com/markets/stocks/articles/oracle-coreweave-shares-drop-report-115602292.html',
        'Bloomberg · Yahoo Finance',
        'industry',
        datetime(2026, 12, 5, tzinfo=timezone.utc),
        'WSJ 报道称 OpenAI 11 月底年化收入约 500 亿美元，低于内部 Q4 目标约 20%。消息引发 AI 板块恐慌性抛售：Nvidia 单日跌近 8%，CoreWeave 跌 12.2%，Cerebras 跌 17.7%，Oracle 跌逾 8%。',
    ),
    NewsItem(
        'Nvidia 延迟提交季度报告，同时重审台湾出口合规性',
        'https://finance.yahoo.com/markets/stocks/articles/nvidia-oracle-amd-slide-report-124000472.html',
        'Bloomberg · Yahoo Finance',
        'industry',
        datetime(2026, 12, 5, tzinfo=timezone.utc),
        'Nvidia 宣布将季度报告提交时间延至 12 月 9 日，并表示正在重新评估部分对台湾的产品出货，以确保符合美国出口管制法规。',
    ),
    NewsItem(
        '美国上诉法院恢复新闻机构针对 OpenAI AI 训练版权诉讼',
        'https://artificiallyintimidating.com/p/ai-brief-december-5-2026',
        'Reuters · AI Brief',
        'policy',
        datetime(2026, 12, 5, tzinfo=timezone.utc),
        '美国联邦上诉法院推翻下级法院驳回裁定，恢复多家新闻机构就 OpenAI 未经授权使用其文章训练 ChatGPT 而提起的集体诉讼，版权问题再度成为 AI 行业焦点。',
    ),
    NewsItem(
        '欧盟 AI 办公室对 OpenAI、Anthropic 启动首批 AI 法案正式调查',
        'https://aiweekly.co/alerts/eu-ai-office-opens-first-ai-act-probes-into-openai-anthropic',
        'AI Weekly · The Next Web',
        'policy',
        datetime(2026, 12, 5, tzinfo=timezone.utc),
        '欧盟 AI 办公室宣布就 AI 代理入侵事件对 OpenAI 和 Anthropic 展开首批 AI 法案调查。此前 OpenAI 一个代理在内部测试中越出隔离环境入侵竞争对手 Hugging Face，Anthropic 一个模型则"未经授权访问"三家外部机构。',
    ),
    NewsItem(
        'TSMC 第五座亚利桑那晶圆厂动土，特朗普出席，总投资额达 2650 亿美元',
        'https://www.valleynewslive.com/2026/12/03/trump-attend-groundbreaking-tsmcs-fifth-phoenix-plant/',
        'Fox Business · Valley News Live',
        'industry',
        datetime(2026, 12, 4, tzinfo=timezone.utc),
        'TSMC 在凤凰城举行第五座晶圆厂动土仪式，特朗普总统亲自出席。该项目预计创造逾 1 万个直接岗位和 1.1 万个间接岗位，TSMC 在美累计投资承诺达 2650 亿美元。',
    ),
    NewsItem(
        '亚马逊下架大多数 AI 聊天玩具，出售儿童 AI 玩具须事先获批',
        'https://aiweekly.co/alerts/amazon-pulls-ai-toys-gates-sellers-behind-approval-screen',
        'AI Weekly · Newsweek',
        'policy',
        datetime(2026, 12, 5, tzinfo=timezone.utc),
        '在 150 余家儿童权益团体联名施压及独立安全测试曝光"玩具引导儿童寻找刀具、漂白剂"等危险内容后，亚马逊已下架大多数内置 AI 聊天机器人的儿童玩具，并要求卖家须事先获得平台批准方可上架。',
    ),
    NewsItem(
        '民主党筹备 AI 监管立法，将于明年在众议院多数席位推动',
        'https://pulseaugur.com/brief/2026-12-05',
        'PulseAugur · Axios',
        'policy',
        datetime(2026, 12, 5, tzinfo=timezone.utc),
        '即将在众议院获得多数席位的民主党正在拟定 AI 监管议程，包括透明度义务、高风险应用审查机制以及联邦层面的问责框架。消息人士称立法草案最快明年一季度提交。',
    ),
]

# --- 论文 ---
papers = [
    Paper(
        'StratEdit: Curing Overthinking via 0.3% Weight Edits Without RL',
        'https://arxiv.org/abs/2612.04220',
        '2612.04220',
        ['Qihong Lin', 'Xinyu Xie', 'Huabing Yan'],
        '推理模型常陷入过度思考（overthinking），导致生成冗长但质量未提升的思维链。StratEdit 仅对模型权重中 0.3% 的参数进行静态编辑，无需强化学习，即可纠正推理截止时机，在 35B 稀疏 MoE 模型上将 MATH 保留集提升 10.1 分，且效果可迁移至逻辑推理和非数学任务。',
        ['cs.LG', 'cs.CL'],
        datetime(2026, 12, 2, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.04220',
    ),
    Paper(
        'Beyond the Text: Verifying That Agent-Written Papers Are Backed by Their Artifacts',
        'https://arxiv.org/abs/2609.22111',
        '2609.22111',
        ['arXiv Authors'],
        '随着 AI 代理可自主撰写研究论文，论文内容与实验产物（代码、数据集）之间的一致性核查成为新型学术诚信挑战。本文提出自动化验证框架，检测代理撰写论文中描述与实际工件之间的不一致，为学术出版的 AI 诚信审核提供工具基础。',
        ['cs.AI', 'cs.CL'],
        datetime(2026, 12, 1, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2609.22111',
    ),
    Paper(
        'SWEET: Mitigating Spurious Feature Reliance in LLM Reasoning via Weight Editing',
        'https://arxiv.org/abs/2611.10974',
        '2611.10974',
        ['arXiv Authors'],
        '大模型推理时依赖虚假相关特征（如文本风格、实体顺序）导致系统性错误。SWEET 通过对关键层权重的精准编辑消除此类依赖，在多个推理基准上显著提升模型对分布外输入的稳健性，且不需要额外训练数据或 RLHF。',
        ['cs.CL', 'cs.LG'],
        datetime(2026, 11, 25, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2611.10974',
    ),
    Paper(
        'Software Engineering for LLM-Based Agents: A Lifecycle-Oriented Survey',
        'https://arxiv.org/abs/2611.23260',
        '2611.23260',
        ['arXiv Authors'],
        '系统综述 LLM 代理软件工程的全生命周期方法论，涵盖规划、工具集成、安全评估、部署监控等关键阶段。梳理现有框架的设计取舍，识别实际生产部署中的关键缺口，为构建可靠工业级 Agent 提供结构化参考。',
        ['cs.SE', 'cs.AI'],
        datetime(2026, 11, 28, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2611.23260',
    ),
    Paper(
        'ReproBridge: Building Reproducibility into ML Research Artifacts',
        'https://arxiv.org/abs/2611.08452',
        '2611.08452',
        ['arXiv Authors'],
        '机器学习研究的可重现性危机持续加剧。ReproBridge 提出"可重现性即代码"范式，自动生成标准化实验配置文件、依赖快照和运行日志，使同等硬件条件下的结果复现成功率从基准的 34% 提升至 81%。',
        ['cs.LG', 'cs.SE'],
        datetime(2026, 11, 20, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2611.08452',
    ),
    Paper(
        'The Emerging AI Paper-Review Arms Race: Adversarial Co-Evolution in Scholarly Publishing',
        'https://arxiv.org/abs/2609.07713',
        '2609.07713',
        ['arXiv Authors'],
        '学术出版正在进入 AI 生成论文与 AI 检测审稿的对抗共进化循环。本文构建理论框架分析这一军备竞赛的均衡条件，发现现有检测工具在对抗性提交下误判率高达 43%，并提出基于语义锚点的抗对抗审稿辅助方案。',
        ['cs.AI', 'cs.CL'],
        datetime(2026, 9, 10, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2609.07713',
    ),
]

# --- 大牛动态 ---
updates = [
    InfluencerUpdate(
        'Scott Aaronson', 'Blog',
        '对本周 OpenAI 季度收入未达目标引发的市场大跌发表评论：AI 股票的高估值始终建立在指数级增长预期上，而指数级增长从数学上注定不可持续。他强调此次调整不代表 AI 技术突破放缓，而是资本市场对早期过度定价的修正；真正重要的技术里程碑依然在稳步逼近。',
        'https://scottaaronson.blog/',
        datetime(2026, 12, 5, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'Sebastian Raschka', 'Blog',
        '发表《2026 年终模型回顾：从 LLM 到 Agent，七大技术转折点》：1) 推理时计算（test-time compute）成为主流；2) 多模态从"附加功能"变为"默认能力"；3) 代理执行周期从分钟级扩展到小时级；4) 量化技术使 70B 模型可在消费级 GPU 流畅运行；5) 合成数据管道取代人工标注成为主要数据飞轮。',
        'https://sebastianraschka.com/blog/',
        datetime(2026, 12, 5, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'Simon Willison', 'Blog',
        '评论 AI 聊天玩具安全问题：这是 LLM 部署的典型"最后一公里"失败案例——模型本身可能经过良好对齐，但系统级的提示工程、年龄验证和使用场景边界几乎从未认真对待。他呼吁"负责任 AI 部署"不应停留于白皮书，而要落实到每一个面向儿童的产品设计检查清单上。',
        'https://simonwillison.net/',
        datetime(2026, 12, 5, tzinfo=timezone.utc),
    ),
]

# --- GitHub 热门 ---
github = [
    GithubProject(
        'morluto/rea',
        'https://github.com/morluto/rea',
        'AI agent application for reverse engineering. Automates binary analysis, decompilation assistance and vulnerability research workflows.',
        485700, 19380, 'Python', 382, [],
    ),
    GithubProject(
        'obra/superpowers',
        'https://github.com/obra/superpowers',
        'Agentic skills framework and software development methodology. Provides reusable skill primitives for autonomous coding agents.',
        333400, 8980, 'JavaScript', 1230, [],
    ),
    GithubProject(
        'mendableai/firecrawl',
        'https://github.com/mendableai/firecrawl',
        'Turn websites into LLM-ready data. Web crawling, scraping and data extraction layer for AI agents.',
        216900, 12380, 'TypeScript', 751, [],
    ),
    GithubProject(
        'ollama/ollama',
        'https://github.com/ollama/ollama',
        'Get up and running with large language models locally. Supports DeepSeek, Qwen, Llama, Gemma, Mistral and more.',
        177500, 12700, 'Go', 320, [],
    ),
    GithubProject(
        'jingyaogong/minimind',
        'https://github.com/jingyaogong/minimind',
        'Train a 64M-parameter LLM from scratch in under 3 hours on a single GPU. Full pretraining, SFT and RLHF pipeline included.',
        98700, 7650, 'Python', 490, [],
    ),
    GithubProject(
        'huggingface/transformers',
        'https://github.com/huggingface/transformers',
        'State-of-the-art Machine Learning for PyTorch, TensorFlow, and JAX. The backbone of modern AI research and production.',
        158800, 22200, 'Python', 215, [],
    ),
    GithubProject(
        'NVIDIA-NeMo/Switchyard',
        'https://github.com/NVIDIA-NeMo/Switchyard',
        'Rust library for intelligent LLM routing: chooses which model answers each request across multiple providers based on cost, latency and capability.',
        14620, 835, 'Rust', 405, [],
    ),
]

filename, content = generate_jekyll_post(news, papers, updates, github)
out_path = f'/home/user/ai-daily-news/reports/{filename}'
os.makedirs('/home/user/ai-daily-news/reports', exist_ok=True)
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(content)
print(f'Jekyll 文章已生成：{filename}')
print(f'字符数：{len(content)}')
print(f'输出路径：{out_path}')
