"""生成今日 Jekyll 博客文章 - 2026-12-04 (standalone, no external deps)"""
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
}
CATEGORY_NAMES = {
    "industry": "产业动态", "research": "研究前沿", "newsletter": "社区通讯",
    "tools": "工具生态", "tutorial": "教程分享", "influencer": "大牛博客", "general": "综合资讯",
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
    now_utc = datetime(2026, 12, 4, 0, 5, 0, tzinfo=timezone.utc)
    date_str = now_utc.strftime("%Y-%m-%d")
    jekyll_date = now_utc.strftime("%Y-%m-%d %H:%M:%S +0000")
    title_date = now_utc.strftime("%Y年%m月%d日")
    filename = f"{date_str}-ai-daily-news.md"

    description = (
        f"今日 AI 速报：{len(news_items)} 条资讯"
        f" · {len(papers)} 篇论文"
        f" · {len(github_projects)} 个热门项目"
    )

    tag_set = {"人工智能", "AI日报", "每日新闻"}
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
        'Anthropic AI 发现理论可破解格密码学方案，NSA 加急推进量子抗性安全迁移',
        'https://www.technologyreview.com/2026/12/01/1150237/anthropics-bombshell-cryptography-breakthrough-is-kind-of-fine-actually/',
        'MIT Technology Review · Forbes',
        'industry',
        datetime(2026, 12, 4, tzinfo=timezone.utc),
        'Anthropic 发布四篇理论论文，称其 AI 模型发现了一种求解格密码学底层数学难题的新方法，涉及后量子标准 ML-KEM 和 ML-DSA。密码学专家 Scott Aaronson 评估认为"不会对现有密码系统构成迫在眉睫的威胁"，NSA 随即要求敏感网络加快量子抗性迁移。',
    ),
    NewsItem(
        'AI 正在引爆网络攻击浪潮，美政府将 AI 密码学发现定性为"重大地震"',
        'https://cnbc.com/2026/12/03/ai-cybersecurity-post-quantum-encryption.html',
        'CNBC',
        'industry',
        datetime(2026, 12, 3, tzinfo=timezone.utc),
        'CNBC 综合报道指出，AI 技术正系统性地加速网络攻击的规模与速度，同时 Anthropic 的密码学突破被美国政府内部人士形容为"重大地震"。多家网络安全公司表示 AI 辅助攻击已在过去一年内翻倍。',
    ),
    NewsItem(
        'Amazon 发布开放权重代理编程模型 Ergo，支持本地部署与工具调用',
        'https://tech.yahoo.com/ai/',
        'Yahoo Tech · Amazon',
        'tools',
        datetime(2026, 12, 3, tzinfo=timezone.utc),
        'Amazon 推出开放权重代理编程模型 Ergo，专为自主代码生成和工具调用优化，支持本地部署。初始版本提供 7B 和 70B 两种规模，在 SWE-bench 验证集上获得与同级闭源模型相当的分数，开发者社区反响热烈。',
    ),
    NewsItem(
        'Meta 发布 Charm AI 随身设备，售价 299 美元，主打离线隐私保护',
        'https://tech.yahoo.com/ai/',
        'Yahoo Tech · Meta',
        'tools',
        datetime(2026, 12, 3, tzinfo=timezone.utc),
        'Meta 正式发布 Charm AI 随身设备，售价 299 美元，内置边缘推理芯片，主打离线处理保护用户隐私。设备搭载定制化小型语言模型，可在无网络连接下完成日历管理、语音备忘录和实时翻译等任务。',
    ),
    NewsItem(
        '阿姆斯特丹 Icecat 以 1.55 亿欧元起诉 OpenAI，指控 ChatGPT 未授权使用训练数据',
        'https://finance.yahoo.com/technology/ai/',
        'Yahoo Finance · Reuters',
        'industry',
        datetime(2026, 12, 3, tzinfo=timezone.utc),
        '电商数据公司 Icecat 在阿姆斯特丹法院对 OpenAI 提起 1.55 亿欧元诉讼，指控 ChatGPT 在未经授权情况下大规模抓取其产品目录和描述数据用于模型训练，是欧洲针对生成式 AI 知识产权问题的又一重大法律行动。',
    ),
    NewsItem(
        '佛罗里达上诉法院要求调查狱中囚犯使用 AI 生成含幻觉案例引用的法律文书',
        'https://yahoo.com/news/us/articles/florida-court-seeks-investigation-prison-231618190.html',
        'Yahoo News · Reuters',
        'general',
        datetime(2026, 12, 3, tzinfo=timezone.utc),
        '佛罗里达上诉法院要求监狱官员展开调查，确认一名囚犯是否使用 AI 工具生成了包含"幻觉"案例引用的法律文书。法官指出部分引用的案件根本不存在，该案成为美国司法系统应对 AI 滥用的典型案例。',
    ),
    NewsItem(
        '比特币遭受压力：美国 AI 密码学警告引发加密资产市场动荡',
        'https://coindesk.com/tech/2026/12/03/u-s-says-ai-discoveries-affect-cryptography-in-use-is-bitcoin-s-math-at-risk',
        'CoinDesk',
        'industry',
        datetime(2026, 12, 3, tzinfo=timezone.utc),
        '美国政府就 AI 密码学发现发出警告后，比特币短时下跌超 8%。CoinDesk 分析指出当前 AI 能力尚不足以威胁比特币的椭圆曲线加密，但量子计算与 AI 结合的长期风险促使业界重新审视 BTC 的长远安全性。',
    ),
]

# --- 论文 ---
papers = [
    Paper(
        'Grounded Policy Learning for Computer Use Agents',
        'https://arxiv.org/abs/2612.04357',
        '2612.04357',
        ['arXiv Authors'],
        '针对计算机使用代理中"表面行为与实际环境接地气"之间长期存在的鸿沟，提出接地策略学习方法。通过将视觉感知与 UI 语义状态显式绑定，使代理在未见过的桌面环境中操作成功率提升约 22%，对真实部署具有重要意义。',
        ['cs.AI', 'cs.LG'],
        datetime(2026, 12, 4, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.04357',
    ),
    Paper(
        'EMMA: Emotion-Disentangled Memory Management Framework for LLM Agents',
        'https://arxiv.org/abs/2612.01725',
        '2612.01725',
        ['arXiv Authors'],
        '现有 Agent 将情感信息作为普通上下文 token 处理，导致情感噪声干扰长期记忆检索。EMMA 框架将情感表征与事实记忆显式解耦，在情感敏感对话任务中将记忆召回准确率提升 18%，同时降低无关情感内容对决策的干扰。',
        ['cs.CL', 'cs.AI'],
        datetime(2026, 12, 1, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.01725',
    ),
    Paper(
        'Beyond Binary Benchmarks: Telemetry-Grounded Evaluation of On-Device Computer-Using Agents',
        'https://arxiv.org/abs/2612.02758',
        '2612.02758',
        ['arXiv Authors'],
        '提出以设备遥测数据（系统调用、UI 事件流、资源消耗）作为代理行为的客观评估基础，超越传统二元成功/失败指标。在端侧计算机使用代理评测中引入多维连续评分体系，更细粒度地区分不同代理在实际操作中的能力差异。',
        ['cs.AI', 'cs.HC'],
        datetime(2026, 12, 3, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.02758',
    ),
    Paper(
        'CUAnything: Turning Programmatic Workflows into Computer-Use Environments',
        'https://arxiv.org/abs/2612.02927',
        '2612.02927',
        ['arXiv Authors'],
        '提出将任意程序化工作流自动转化为计算机使用评测环境的框架，大幅降低构建新 Computer-Use 基准的成本。系统可从 Zapier 或 Make 等自动化平台导入工作流规则，自动生成对应的可执行测试场景，使研究者无需手动编写脚本即可扩展评测集。',
        ['cs.AI', 'cs.SE'],
        datetime(2026, 12, 3, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.02927',
    ),
    Paper(
        'GLIMPSE: Grounding LLM Agents in Live Map Services',
        'https://arxiv.org/abs/2612.00323',
        '2612.00323',
        ['arXiv Authors'],
        '提出 GLIMPSE 框架，将 LLM 代理与实时地图服务（如 Google Maps API、OpenStreetMap）深度集成，使代理能够执行真实地理空间推理任务。在导航规划、POI 搜索和路径优化场景中显著优于仅依赖模型内部地理知识的基线方案。',
        ['cs.AI', 'cs.CL'],
        datetime(2026, 12, 2, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.00323',
    ),
]

# --- 大牛动态 ---
updates = [
    InfluencerUpdate(
        'Scott Aaronson', 'Blog',
        '在个人博客详细分析 Anthropic 密码学突破：技术上这是格密码学领域真正新颖的理论进展，但将其破解 ML-KEM 实际化所需的计算资源大到荒谬——需要一台"完美高效的星系大小的计算机"。他认为此次事件最重要的意义在于：AI 实验室主动预先向政府和密码学社区披露潜在风险，这种负责任的信息共享机制值得业界推广。',
        'https://scottaaronson.blog/',
        datetime(2026, 12, 4, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'Chris Peikert (密码学家)', 'Blog',
        '对 Anthropic 格密码学发现发表技术评论：论文中的算法确实新颖，但其复杂度分析表明针对 128 位安全参数的实际攻击需要指数级资源。他指出媒体报道严重夸大了实际威胁，建议普通用户和组织不必立即更换加密基础设施，但支持 NIST 和 NSA 加快量子抗性迁移时间表。',
        'https://web.eecs.umich.edu/~cpeikert/',
        datetime(2026, 12, 4, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'CMU Machine Learning Blog', 'Blog',
        '发表新文《Safety Nudges: Supporting User Judgment in the Age of AI Chatbots》，提出"安全轻推"设计框架：在不剥夺用户自主性的前提下，通过界面设计和上下文提示引导用户对 AI 输出进行批判性评估。研究基于 1,200 名参与者的用户实验，发现适当的轻推设计可将用户识别 AI 错误的能力提升约 31%。',
        'https://blog.ml.cmu.edu/',
        datetime(2026, 12, 2, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'Sebastian Raschka', 'Blog',
        '在个人博客分享关于小型语言模型训练效率的最新实验总结：在资源受限场景下，混合精度训练配合梯度检查点可将 7B 参数模型的显存占用降低约 40%，同时不显著影响收敛速度。他还评测了 Amazon Ergo 7B 模型，认为其在代码任务上与同等规模开源模型相比具有竞争力。',
        'https://sebastianraschka.com/blog/',
        datetime(2026, 12, 3, tzinfo=timezone.utc),
    ),
]

# --- GitHub 热门 ---
github = [
    GithubProject(
        'obra/superpowers',
        'https://github.com/obra/superpowers',
        'Agentic skills framework and software development methodology. Provides reusable skill primitives for autonomous coding agents.',
        332170, 8940, 'JavaScript', 1024, [],
    ),
    GithubProject(
        'mendableai/firecrawl',
        'https://github.com/mendableai/firecrawl',
        'Turn websites into LLM-ready data. Web crawling, scraping and data extraction layer for AI agents.',
        216148, 12300, 'TypeScript', 760, [],
    ),
    GithubProject(
        'morluto/rea',
        'https://github.com/morluto/rea',
        'AI agent application for reverse engineering. Automates binary analysis, decompilation assistance and vulnerability research workflows.',
        485318, 19200, 'Python', 650, [],
    ),
    GithubProject(
        'jingyaogong/minimind',
        'https://github.com/jingyaogong/minimind',
        'Train a 64M-parameter LLM from scratch in under 3 hours on a single GPU. Full pretraining, SFT and RLHF pipeline included.',
        98400, 7620, 'Python', 580, [],
    ),
    GithubProject(
        'NVIDIA-NeMo/Switchyard',
        'https://github.com/NVIDIA-NeMo/Switchyard',
        'Rust library for intelligent LLM routing: chooses which model answers each request across multiple providers based on cost, latency and capability.',
        14200, 820, 'Rust', 420, [],
    ),
    GithubProject(
        'Claude-BugHunter/claude-bughunter',
        'https://github.com/Claude-BugHunter/claude-bughunter',
        'Bundle of 85 AI-powered skills for bug hunting and red-team security work. Integrates with Claude Code for autonomous vulnerability research.',
        28700, 1540, 'Python', 390, [],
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
