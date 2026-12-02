"""生成今日 Jekyll 博客文章 - 2026-12-02 (standalone, no external deps)"""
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
    now_utc = datetime(2026, 12, 2, 0, 5, 0, tzinfo=timezone.utc)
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
        'EU AI Act Article 50 今日正式对全部存量系统生效，违规最高罚款 €3500 万',
        'https://commission.europa.eu/news-and-media/news/safer-and-more-transparent-ai-2026-08-02_en',
        'EU AI Office',
        'industry',
        datetime(2026, 12, 2, tzinfo=timezone.utc),
        'EU AI Act 第 50 条"透明度义务"于今日对 2026 年 8 月 2 日前已投入市场的 AI 系统全面生效，过渡期结束。生成式 AI 须嵌入机器可读标注；违规最高罚款 €3500 万或全球营业额 7%。',
    ),
    NewsItem(
        'Anthropic 宣布不再发布内部代号"Model 2"，因能力超出安全评估范围',
        'https://www.axios.com/2026/08/14/anthropic-model-2-ai-risk',
        'Axios',
        'industry',
        datetime(2026, 12, 2, tzinfo=timezone.utc),
        'Anthropic 决定不发布"Model 2"，原因是该模型展示出超越旗舰 Mythos 的能力，触发了 RSP 安全评估门槛。这是业界首次有头部实验室因自评安全结果公开选择不发布已训练完成的模型。',
    ),
    NewsItem(
        'AI 2027 团队最新预测：超人类 AI 研究员到来时间提前至 2027 年中',
        'https://www.lesswrong.com/posts/qPco9BX5kmKCDzzW9/clarifying-how-our-ai-timelines-forecasts-have-changed',
        'AI Futures Project · LessWrong',
        'research',
        datetime(2026, 11, 10, tzinfo=timezone.utc),
        '作者 Kokotajlo 将"超人类 AI 研究员"出现中位时间从 2028 年底上调至 2027 年 5 月，引述 METR 数据预计 Anthropic 研发将于 2027 年 11 月实现 95% 自动化。',
    ),
    NewsItem(
        '巴黎 AI 安全宣言签署 23 天后：OpenAI、Anthropic 承诺建立紧急关机机制，Google/Meta 缺席',
        'https://thenextweb.com/news/paris-call-ai-safety-openai-anthropic-cesia',
        'The Next Web · Élysée Palace',
        'industry',
        datetime(2026, 12, 2, tzinfo=timezone.utc),
        '11 月 9 日巴黎峰会发布的《AI 安全宣言》，OpenAI 与 Anthropic 签署（共 10 家企业），承诺内置紧急关闭机制。Google、Meta 和 xAI 均未在签署方之列。宣言未设时间表或制裁条款。',
    ),
    NewsItem(
        'Google Gemini 4 Neon 现为最具性价比的 Gemini 4 系列模型，Carbon 涨价后差距扩大',
        'https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-neon/',
        'Google DeepMind',
        'tools',
        datetime(2026, 11, 18, tzinfo=timezone.utc),
        'Carbon 和 Argon 入门价于 12 月 1 日到期后升至 $4/$20 per 1M tokens，Neon（$3/$15）现比 Carbon 便宜 25% 且速度快 3 倍。可通过 Gemini API、AI Studio 及 Gemini for Business 访问。',
    ),
    NewsItem(
        'Meta Muse Ember 上线：首个基于 Muse Wonder Full 训练的小型 Agent 专用模型',
        'https://thenewstack.io/meta-muse-ember-launch/',
        'Meta AI · The New Stack',
        'tools',
        datetime(2026, 11, 28, tzinfo=timezone.utc),
        'Muse Ember 专为高并发 Agent 子任务设计，支持 100 万 Token 上下文，定价 $0.10/$0.50 per 1M tokens，仅为 Wonder Full 的约 1/20。首个用 Wonder Full 蒸馏训练的模型，标志 Meta 形成 Agent 分层架构。',
    ),
    NewsItem(
        '英国首相宣布主持新 AI 内阁委员会，推动国际 AI 安全保障框架',
        'https://www.newsbytesapp.com/news/science/google-launches-gemini-4-neon-ai-model-check-features/story',
        'UK Government',
        'industry',
        datetime(2026, 12, 1, tzinfo=timezone.utc),
        '英国首相将亲自主持新 AI 内阁委员会，推动国际 AI 安全与监管合作，被视为继 2023 年布莱奇利峰会后进一步巩固 AI 治理领导地位的信号。',
    ),
]

# --- 论文 ---
papers = [
    Paper(
        'EnvOpt: Closed-Loop Environment Optimization for Agent Post-Training',
        'https://arxiv.org/abs/2611.41901',
        '2611.41901',
        ['arXiv Authors'],
        '提出闭环环境优化框架 EnvOpt，让可执行训练环境与工具使用 Agent 协同进化。Agent 探索失败后，环境自动调整任务分布与难度曲线，使后训练阶段始终在"能力边界"上训练。在代码生成和工具调用基准上比固定环境基线提升约 15%。',
        ['cs.AI', 'cs.LG'],
        datetime(2026, 12, 1, tzinfo=timezone.utc),
        None,
    ),
    Paper(
        'SelfGuard: Self-Supervised Deviation Modeling for Multi-Modal Jailbreak Detection',
        'https://arxiv.org/abs/2611.41910',
        '2611.41910',
        ['arXiv Authors'],
        '通过建模正常跨模态行为的偏差来检测多模态越狱攻击，无需标注越狱样本即可自监督训练。在图文混合越狱测试集上误报率比现有方法低 40%，对新型未见攻击保持强泛化能力。',
        ['cs.CR', 'cs.AI'],
        datetime(2026, 12, 1, tzinfo=timezone.utc),
        None,
    ),
    Paper(
        'Are AI Watermarks Valid?',
        'https://arxiv.org/abs/2611.41706',
        '2611.41706',
        ['arXiv Authors'],
        '对主流 AI 生成文本水印方案进行系统性有效性审计，发现多数无法满足宣称的 FPR < 1% 目标。当生成分布与训练分布偏移时水印失效率大幅上升，对欧盟 AI Act Article 50 水印执行路径具有直接政策影响。',
        ['cs.CR', 'cs.LG'],
        datetime(2026, 12, 1, tzinfo=timezone.utc),
        None,
    ),
    Paper(
        'MExAS: Measuring Exhaustive Agentic Search',
        'https://arxiv.org/abs/2611.41869',
        '2611.41869',
        ['arXiv Authors'],
        '构建基准 MExAS，评估 LLM Agent 是否能在语料库中找到"所有"相关答案而非仅找到 top-k。现有最优 Agent 在穷举搜索任务上召回率普遍低于 60%，主因是 Agent 过早停止探索，为深度研究等高召回场景提供系统性评估工具。',
        ['cs.AI', 'cs.IR'],
        datetime(2026, 12, 1, tzinfo=timezone.utc),
        None,
    ),
    Paper(
        'FLAME: Federated Laplace-Aligned Mixture of Experts for Personalized LLM Fine-Tuning',
        'https://arxiv.org/abs/2611.41732',
        '2611.41732',
        ['arXiv Authors'],
        '将联邦 LoRA 微调、拉普拉斯近似与专家混合（MoE）结合，实现有不确定性估计的个性化 LLM 微调。在医疗对话和法律文本微调基准上超过 FedLoRA 约 12%，在个性化与隐私保护之间取得新的 Pareto 前沿。',
        ['cs.LG', 'cs.AI'],
        datetime(2026, 12, 1, tzinfo=timezone.utc),
        None,
    ),
]

# --- 大牛动态 ---
updates = [
    InfluencerUpdate(
        'Gary Marcus', 'Blog',
        '在 Substack 发文分析《巴黎 AI 安全宣言》的实质意义：宣言中"紧急关机"承诺的技术定义严重缺失——什么触发条件、由谁决定、在多长时间内完成，均无约束性条款。他批评这类政策宣言在缺乏可操作技术标准时更接近公关行为，并再次呼吁建立独立学术机构主导的能力评估标准。',
        'https://garymarcus.substack.com/',
        datetime(2026, 12, 1, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'Simon Willison', 'Blog',
        '分析了 Anthropic 拒绝发布"Model 2"这一决定的深远含义：这是头部实验室在自愿放弃商业竞争优势与安全评估结果的稀有案例。他同时指出，此事凸显了 RSP 类似框架的实际可操作性——当政策被真正执行时会产生哪些现实约束。',
        'https://simonwillison.net/',
        datetime(2026, 12, 2, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'Dario Amodei (Anthropic)', 'Blog',
        '通过 Anthropic 官方渠道证实：公司决定不发布"Model 2"系基于内部 RSP 安全评估的主动选择，并非来自政府压力。Amodei 强调这一决定体现了"安全优先"的核心承诺，同时透露公司正在与外部独立审计方合作以建立可供行业参考的透明评估框架。',
        'https://www.anthropic.com/news',
        datetime(2026, 12, 2, tzinfo=timezone.utc),
    ),
]

# --- GitHub 热门 ---
github = [
    GithubProject(
        'VoltAgent/awesome-ai-agent-papers',
        'https://github.com/VoltAgent/awesome-ai-agent-papers',
        '2026 年 AI Agent 研究论文精选集，涵盖 Agent 工程、记忆、评估、工作流和自主系统。受 Anthropic 安全决定驱动大量研究者涌入。',
        29400, 1800, 'Markdown', 620, [],
    ),
    GithubProject(
        'stablyai/orca',
        'https://github.com/stablyai/orca',
        'Multi-coding-agent orchestration tool supporting Claude Code, Codex and Cursor agents in parallel.',
        119100, 7650, 'Python', 600, [],
    ),
    GithubProject(
        'NY1024/AgentSafety-Papers',
        'https://github.com/NY1024/AgentSafety-Papers',
        'Daily auto-updated tracker of LLM agent security and safety papers on arXiv. Surging amid EU AI Act and Anthropic policy discussions.',
        8100, 510, 'Python', 340, [],
    ),
    GithubProject(
        'patchy631/ai-engineering-hub',
        'https://github.com/patchy631/ai-engineering-hub',
        '93+ hands-on AI engineering tutorials covering RAG, agents, multimodal pipelines and production deployment.',
        41500, 5350, 'Jupyter Notebook', 90, [],
    ),
    GithubProject(
        'microsoft/graphrag',
        'https://github.com/microsoft/graphrag',
        '图谱增强 RAG 框架，将知识图谱与大模型检索增强生成结合。受 MExAS 穷举搜索召回率研究引发的高召回 RAG 讨论驱动重回热门榜单。',
        24800, 2100, 'Python', 150, [],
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
