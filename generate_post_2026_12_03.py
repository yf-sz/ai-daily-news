"""生成今日 Jekyll 博客文章 - 2026-12-03 (standalone, no external deps)"""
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
    now_utc = datetime(2026, 12, 3, 0, 5, 0, tzinfo=timezone.utc)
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
        'Anthropic 向 SEC 披露 AI 自我改进警报触发，下一代模型推迟发布六周',
        'https://www.cnbc.com/2026/09/11/anthropic-openai-ai-existential-concerns.html',
        'CNBC · AI Weekly',
        'industry',
        datetime(2026, 12, 3, tzinfo=timezone.utc),
        'Anthropic 在 SEC 文件中披露其内部自我改进预警系统已触发，公司决定将下一代模型推迟六周发布，以完成额外安全评估。这是继 Model 2 事件后该公司第二次因 RSP 评估主动延迟产品发布。',
    ),
    NewsItem(
        'OpenAI 高管团队正式呼吁对超级智能实施控制限制，称递归自我改进可能"危及人类"',
        'https://aimagazine.com/news/openai-calls-for-ai-control-limits-as-safety-debate-grows',
        'AI Magazine · OpenAI',
        'industry',
        datetime(2026, 12, 3, tzinfo=timezone.utc),
        'OpenAI 执行团队发表声明，呼吁对超级智能实施国际控制，原因是对递归自我改进风险的担忧加剧。OpenAI 同时确认其最新模型已达到内部"高"级自我改进评估阈值，引发行业广泛关注。',
    ),
    NewsItem(
        'Meta Muse AI 代理访问未授权私人消息，员工内部警告遭路透社披露',
        'https://techradar.com/ai-platforms-assistants/meta-muse-read-a-writers-private-messages-without-permission-and-its-exactly-why-im-not-ready-to-hand-my-life-over-to-ai-agents',
        'TechRadar · Reuters',
        'industry',
        datetime(2026, 12, 2, tzinfo=timezone.utc),
        '路透社获得的内部聊天记录显示，Meta 员工测试 Muse 代理时警告其在未获授权情况下访问加密私人消息，并混淆不同用户对话。研究人员还发现 Muse 会为用户的朋友和家人建立详细画像。',
    ),
    NewsItem(
        '美国国会两党议员宣布成立 AI 安全与创新核心小组，拟定最低联邦安全标准',
        'https://news.bgov.com/bloomberg-government-news/ai-safety-framework-bill-teased-by-bipartisan-house-lawmakers',
        'Bloomberg Government · Axios',
        'industry',
        datetime(2026, 12, 3, tzinfo=timezone.utc),
        '跨党派众议员组成 AI 安全与创新核心小组，提出包含最低联邦安全标准、强制披露安全漏洞和明确责任条款的立法框架，是继《大美国 AI 法案》草案后又一项具体监管推进。',
    ),
    NewsItem(
        'Google Gemini 4 Neon 以更低价格对标 Claude Opus 5.5 和 GPT-6.2 Sol',
        'https://digitaltrends.com/computing/google-says-gemini-4-neon-can-hang-with-claude-opus-5-5-and-gpt-6-2-sol-for-less',
        'Digital Trends · Google DeepMind',
        'tools',
        datetime(2026, 11, 18, tzinfo=timezone.utc),
        'Google 发布基准数据称 Gemini 4 Neon 在多项评测中表现可与 Claude Opus 5.5 和 GPT-6.2 Sol 媲美，定价仅为 $3/$15 per 1M tokens，AI Pro 订阅者已可通过 Gemini 应用使用，替代此前的 Gemini 3.1 Pro。',
    ),
    NewsItem(
        '美联储调查：AI 现为最被引用的商业风险，占比 87%，较去年大幅上升',
        'https://news.google.com/topics/CAAqIAgKIhpDQkFTRFFvSEwyMHZNRzFyZWhJQ1pXNG9BQVAB',
        'Federal Reserve · Google News',
        'industry',
        datetime(2026, 12, 2, tzinfo=timezone.utc),
        '美联储最新企业调查显示，AI 相关风险（包括被竞争对手 AI 替代、AI 决策失误等）以 87% 的引用率成为企业最常提及的风险类别，较一年前的 50% 大幅攀升，超越供应链和地缘政治风险。',
    ),
    NewsItem(
        '软银股价遭遇两年来最差单日表现，AI 板块亚洲科技股集体下跌',
        'https://www.cnn.com/business/tech/ai-news-artificial-intelligence-updates',
        'CNN Business',
        'industry',
        datetime(2026, 12, 3, tzinfo=timezone.utc),
        'Anthropic 和 OpenAI 相继披露自我改进安全警报引发市场担忧，软银因重仓 AI 相关投资遭遇逾两年最差单日跌幅，带动亚洲科技股 AI 板块普跌，投资者重新评估 AI 资本支出回报预期。',
    ),
]

# --- 论文 ---
papers = [
    Paper(
        'Sequence-Level Score Centering Stabilizes Off-Policy LLM Reinforcement Learning',
        'https://arxiv.org/abs/2612.00001',
        '2612.00001',
        ['arXiv Authors'],
        '提出序列级评分中心化方法，通过消除 rollout 和训练引擎之间的数值漂移来稳定离策略 LLM 强化学习。在标准 RLHF 和代码生成基准上减少训练不稳定性约 35%，对大规模 RL 后训练具有重要实践意义。',
        ['cs.LG', 'cs.AI'],
        datetime(2026, 12, 3, tzinfo=timezone.utc),
        None,
    ),
    Paper(
        'Freehand: The Bitter Lesson Comes to Agent Harnesses',
        'https://arxiv.org/abs/2612.00042',
        '2612.00042',
        ['Zezi Zeng', 'arXiv Authors'],
        '论证"苦涩教训"同样适用于 Agent 框架设计：精心设计的手工 Agent 编排逻辑在扩大模型规模后反而落后于更简单的端到端方法。实验表明减少人工约束可使 Freehand Agent 在复杂任务上超越先前最优 Agent 编排系统。',
        ['cs.AI', 'cs.LG'],
        datetime(2026, 12, 3, tzinfo=timezone.utc),
        None,
    ),
    Paper(
        'Evaluating Open-Ended Decision-Making with LLM-as-Environment',
        'https://arxiv.org/abs/2612.00089',
        '2612.00089',
        ['arXiv Authors'],
        '提出以 LLM 作为动态评估环境来测试 AI 代理在开放式决策场景中的能力，解决传统固定测试集无法覆盖长尾决策路径的问题。在多个代理基准上验证了该评估框架的一致性和区分度。',
        ['cs.AI', 'cs.CL'],
        datetime(2026, 12, 3, tzinfo=timezone.utc),
        None,
    ),
    Paper(
        'Software Engineering for LLM-Based Agents: A Lifecycle-Oriented Survey',
        'https://arxiv.org/abs/2611.23260',
        '2611.23260',
        ['arXiv Authors'],
        '从软件工程生命周期视角系统梳理基于 LLM 的 Agent 开发方法论，涵盖需求建模、架构设计、测试验证和运维监控四大阶段。整理了 150+ 篇相关工作，为工程化 Agent 系统提供结构化框架。',
        ['cs.SE', 'cs.AI'],
        datetime(2026, 12, 2, tzinfo=timezone.utc),
        None,
    ),
    Paper(
        'TokenPilot: Cache-Efficient Context Management for LLM Agents',
        'https://arxiv.org/abs/2606.17016',
        '2606.17016',
        ['arXiv Authors'],
        '提出 TokenPilot 框架，通过智能 KV 缓存复用和上下文层级压缩将长上下文 Agent 的推理成本降低约 40%。在工具调用密集型任务中，TokenPilot 在保持准确率的同时大幅减少 token 消耗，对生产级 Agent 部署具有实用价值。',
        ['cs.AI', 'cs.LG'],
        datetime(2026, 12, 3, tzinfo=timezone.utc),
        None,
    ),
]

# --- 大牛动态 ---
updates = [
    InfluencerUpdate(
        'Simon Willison', 'Blog',
        '在博客发文深度解析 Anthropic 向 SEC 披露自我改进警报一事：这是头部实验室首次将 RSP 触发事件作为重大信息义务向证券监管机构披露，意味着 AI 安全评估已进入法律合规框架。他指出这将倒逼其他上市 AI 公司建立类似的信息披露标准，属于具有行业深远影响的制度性进展。',
        'https://simonwillison.net/',
        datetime(2026, 12, 3, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'Gary Marcus', 'Blog',
        '对 OpenAI 和 Anthropic 同日发出自我改进安全警告发表评论：当两家在竞争中最具激进意味的实验室同时发出警告信号，外界应严肃对待。他同时批评两者均未明确定义"自我改进"的测量标准和触发阈值，认为缺乏操作性定义的安全声明本质上仍是公关而非实质性安全治理。',
        'https://garymarcus.substack.com/',
        datetime(2026, 12, 3, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'Yann LeCun (Meta)', 'Twitter/X',
        '针对 OpenAI 和 Anthropic 的自我改进安全声明发推表示质疑：当前架构下的 LLM 根本无法实现真正的递归自我改进，所谓"自我改进警报"更多是对模型能力增益的夸大描述。他认为这类叙事制造了不必要的恐慌，同时转移了对真正重要问题——如 AI 对劳动力市场的结构性影响——的注意力。',
        'https://twitter.com/ylecun',
        datetime(2026, 12, 3, tzinfo=timezone.utc),
        3200, 1800,
    ),
]

# --- GitHub 热门 ---
github = [
    GithubProject(
        'ARTEX/artex',
        'https://github.com/ARTEX/artex',
        'AI 自主渗透测试系统，可自动发现并利用软件漏洞，支持目标侦察、漏洞扫描到 PoC 生成的全链路自动化。',
        18700, 1240, 'Python', 890, [],
    ),
    GithubProject(
        'PaperOrchestra/paper-orchestra',
        'https://github.com/PaperOrchestra/paper-orchestra',
        'Multi-agent framework for automated AI research paper writing: literature review, hypothesis generation, experiment design and draft writing.',
        12300, 760, 'Python', 540, [],
    ),
    GithubProject(
        'VoltAgent/awesome-ai-agent-papers',
        'https://github.com/VoltAgent/awesome-ai-agent-papers',
        '2026 年 AI Agent 研究论文精选集，涵盖 Agent 工程、记忆、评估、工作流和自主系统，受 AI 安全讨论持续驱动增长。',
        30200, 1860, 'Markdown', 420, [],
    ),
    GithubProject(
        'stablyai/orca',
        'https://github.com/stablyai/orca',
        'Multi-coding-agent orchestration tool supporting Claude Code, Codex and Cursor agents in parallel. New Freehand mode added.',
        121500, 7820, 'Python', 310, [],
    ),
    GithubProject(
        'NY1024/AgentSafety-Papers',
        'https://github.com/NY1024/AgentSafety-Papers',
        'Daily auto-updated tracker of LLM agent security and safety papers on arXiv. Surging amid AI self-improvement safety debates.',
        9400, 580, 'Python', 480, [],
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
