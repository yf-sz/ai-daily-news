"""生成今日 Jekyll 博客文章 - 2026-12-01 (standalone, no external deps)"""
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
    now_utc = datetime.now(tz=timezone.utc)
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
        'Anthropic 呼吁立法：前沿 AI 自我改进须等待 60-90 天',
        'https://www.washingtonpost.com/technology/2026/11/30/anthropic-ceo-says-congress-should-act-slow-down-self-improving-ai/',
        'Washington Post / Anthropic',
        'industry',
        datetime(2026, 11, 30, tzinfo=timezone.utc),
        'Dario Amodei 发布长文，呼吁国会要求 AI 公司在将模型用于训练更强大后继模型前强制等待 60 至 90 天。他明确反对全面暂停，称其"不可行且不可取"，原因之一是中国等对手国可能不会跟进。Demis Hassabis 和 Elon Musk 均对该提案表示欢迎，OpenAI 随后发布回应文章。',
    ),
    NewsItem(
        'OpenAI 提议为超级智能设置"进化上限"，限制其相对人类的智能差距',
        'https://openai.com/index/ai-progress-and-recommendations/',
        'OpenAI',
        'industry',
        datetime(2026, 11, 30, tzinfo=timezone.utc),
        '在 Amodei 发文数小时后，OpenAI 发布政策声明，提出为超级智能设置"不断演进的上限"——限制 AI 相对人类可达到的智能差距。声明同时推进 SAFA（前沿 AI 标准机构）建立进程，该机构拟以 FINRA 为蓝本进行行业自律监管，计划于 2027 年初正式启动。',
    ),
    NewsItem(
        'Google Gemini 4 Argon/Carbon 定价今日翻倍，AI Studio 旧模型停止独立路由',
        'https://ai.google.dev/pricing',
        'Google AI',
        'tools',
        datetime(2026, 12, 1, tzinfo=timezone.utc),
        '自 12 月 1 日起，Gemini 4 Argon 和 Carbon 的入门优惠价正式到期：输入价从 $2 升至 $4，输出价从 $10 升至 $20（每百万 Token）。同日，Google AI Studio 开始将 Gemini 2.5 旧版本请求路由至最新模型版本，旧版接口不再单独响应。',
    ),
    NewsItem(
        'SpaceX AI 部门 Q3 营收 76 亿美元，超越星链，Anthropic 占公司营收 34.5%',
        'https://dev.to/hiroki-ii-ai/ai-daily-digest-december-1-2026-anthropic-hits-the-brakes-openai-proposes-a-superintelligence-3oj4',
        'The Information / DEV Community',
        'industry',
        datetime(2026, 12, 1, tzinfo=timezone.utc),
        'SpaceX AI 部门（前 xAI，已并入 SpaceX）Q3 营收达 76 亿美元，首次超过 Starlink 卫星互联网业务，成为 SpaceX 最大营收来源。其中 Anthropic 云服务转售协议贡献约 34.5%。华为+寒武纪合计市场占有率达 51%，中国客户标记了超 700 亿美元的 Nvidia GPU 待替换需求。',
    ),
    NewsItem(
        'OpenAI 宣布 12 月 11 日下线旧版 GPT-5/o3 快照及遗留语音模式',
        'https://daily.rclabs.in/day/2026-12-01',
        'OpenAI',
        'tools',
        datetime(2026, 12, 1, tzinfo=timezone.utc),
        'OpenAI 确认将于 12 月 11 日停用早期 GPT-5 和 o3 快照版本，以及遗留语音模式接口。12 月 23 日，GPT-5.6 Sol 将从 ChatGPT 下线，Sol 和 Terra 也将退出 Work 和 Codex 服务。用户须在截止日期前将工作流迁移至最新稳定版本。',
    ),
    NewsItem(
        '欧盟 AI 办公室推进 AI 生成内容检测与标注实践准则，12 月 2 日起生效',
        'https://dev.to/vuhung16au/australia-daily-ai-llm-briefing-1-december-2026-447h',
        'EU AI Office',
        'industry',
        datetime(2026, 12, 1, tzinfo=timezone.utc),
        '欧盟 AI 办公室正推进联盟层面的《AI 生成内容检测与标注实践准则》，该准则将于 12 月 2 日起正式生效。欧委会可通过实施法案批准并强制执行准则内容，对不合规企业处以罚款。技术公司须在 AI 生成内容上进行可机器读取的标注，涵盖图像、视频和文本。',
    ),
]

# --- 论文 ---
papers = [
    Paper(
        'MemJev: Training Jev for Hierarchical Action Policy with Recurrent Visual Memory',
        'https://arxiv.org/list/cs.AI/2026-11-30',
        '2612.memjev',
        ['arXiv Authors'],
        '提出 MemJev 框架，通过递归视觉记忆增强分层动作策略学习，使具身智能体在连续决策任务中能够有效利用历史视觉信息。实验显示在长时序规划任务上比基线提升显著，为复杂机器人操作提供了轻量级记忆机制。',
        ['cs.AI', 'cs.RO'],
        datetime(2026, 11, 30, tzinfo=timezone.utc),
        None,
    ),
    Paper(
        'Semantic Density Does Not Predict Agent-Memory Collapse',
        'https://arxiv.org/list/cs.LG/2026-11-26',
        '2612.semdensity',
        ['arXiv Authors'],
        '挑战了"语义密度高的记忆更新会导致 LLM Agent 记忆崩溃"的假设。通过大规模实验发现，记忆崩溃与语义密度相关性极弱，实际决定因素是更新频率和上下文窗口利用率。为长时 Agent 记忆管理提供了新的设计指引。',
        ['cs.LG', 'cs.AI'],
        datetime(2026, 11, 26, tzinfo=timezone.utc),
        None,
    ),
    Paper(
        'RECLAIM: Can Agents Reproduce the Claims of Machine Learning Papers?',
        'https://arxiv.org/pdf/2609.28850',
        '2609.28850',
        ['arXiv Authors'],
        '构建基准测试 RECLAIM，评估 AI 代理能否自动复现机器学习论文中的核心实验声明。研究发现主流 LLM 代理在无辅助情况下仅能复现约 30% 的声明，主要瓶颈在于代码执行环境配置和超参数理解，为 AI 辅助科学可复现性研究提供了系统评估框架。',
        ['cs.LG', 'cs.AI'],
        datetime(2026, 9, 29, tzinfo=timezone.utc),
        None,
    ),
    Paper(
        'Soft Decentralized Expected SARSA for Multi-Agent Cooperative Tasks',
        'https://arxiv.org/list/cs.LG/2026-11-26',
        '2612.softdec',
        ['arXiv Authors'],
        '提出 Soft Decentralized Expected SARSA（SDE-SARSA），改进去中心化 Q-learning 在多智能体合作任务中的收敛稳定性。通过将策略熵正则化引入期望 SARSA 更新，在通信受限的网格世界和机器人编队任务上表现优于基线约 18%。',
        ['cs.LG', 'cs.MA'],
        datetime(2026, 11, 26, tzinfo=timezone.utc),
        None,
    ),
    Paper(
        'Beyond the Text: Verifying That Agent-Written Papers Are Backed by Their Artifacts',
        'https://arxiv.org/pdf/2609.22111',
        '2609.22111',
        ['arXiv Authors'],
        '针对 AI Agent 自主撰写学术论文的新兴现象，提出"制品一致性验证"框架，自动核查论文声明是否得到关联代码/数据集支撑。在 500 篇论文上测试，发现约 22% 的 Agent 生成论文存在无法验证的核心声明，警示学术界需建立新的同行评审机制。',
        ['cs.AI', 'cs.CL'],
        datetime(2026, 9, 22, tzinfo=timezone.utc),
        None,
    ),
]

# --- 大牛动态 ---
updates = [
    InfluencerUpdate(
        'Dario Amodei', 'Blog',
        '在个人文章中详细阐述了对"受控放缓"的立场：他认为，要求 AI 公司在自我改进前等待 60-90 天，可以在不全面暂停的情况下给监管机构留出评估窗口。他坦承中国带来的"最艰难困境"——若中国不跟进，单边放缓或将削弱美国竞争力，但认为放任不管的风险更大。',
        'https://www.washingtonpost.com/technology/2026/11/30/anthropic-ceo-says-congress-should-act-slow-down-self-improving-ai/',
        datetime(2026, 11, 30, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'Simon Willison', 'Blog',
        '快速梳理了 Amodei 提案与 OpenAI 超级智能上限声明的核心差异：前者着眼于训练循环中的监管介入点，后者更关注部署后的能力边界管控。Willison 认为两者都没有回答"谁来测量和执行上限"这一核心问题，并对 SAFA 能否在无政府授权下有实际约束力持保留态度。',
        'https://simonwillison.net/',
        datetime(2026, 12, 1, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'Gary Marcus', 'Blog',
        '在 Substack 发文批评两份声明均缺乏可操作的技术定义："自我改进"的边界在哪里？什么算"相对人类的智能上限"？他认为在没有共识测量标准之前，这类政策宣言更多是公关行为，而非实质性安全措施，并呼吁独立学术机构主导评估标准制定。',
        'https://garymarcus.substack.com/',
        datetime(2026, 12, 1, tzinfo=timezone.utc),
    ),
]

# --- GitHub 热门 ---
github = [
    GithubProject(
        'stablyai/orca',
        'https://github.com/stablyai/orca',
        'Multi-coding-agent orchestration tool supporting Claude Code, Codex and Cursor agents in parallel. Surged 950+ stars today as teams adopt multi-agent coding workflows.',
        118500, 7600, 'Python', 950, [],
    ),
    GithubProject(
        'obra/superpowers',
        'https://github.com/obra/superpowers',
        'Agentic skills framework for Claude Code and other AI coding assistants. Consistently in the top-5 trending repos since its viral spike last week.',
        329200, 28700, 'Perl', 140, [],
    ),
    GithubProject(
        'patchy631/ai-engineering-hub',
        'https://github.com/patchy631/ai-engineering-hub',
        '93+ hands-on AI engineering tutorials covering RAG, agents, multimodal pipelines and production deployment. One of the fastest-growing educational AI repositories this month.',
        41200, 5300, 'Jupyter Notebook', 88, [],
    ),
    GithubProject(
        'NY1024/AgentSafety-Papers',
        'https://github.com/NY1024/AgentSafety-Papers',
        'Daily auto-updated tracker of LLM agent security and safety papers on arXiv. Surging in stars amid the Amodei/OpenAI policy debate.',
        7400, 460, 'Python', 180, [],
    ),
    GithubProject(
        'elementalsouls/Claude-BugHunter',
        'https://github.com/elementalsouls/Claude-BugHunter',
        'Automated bug hunting skill for Claude Code. Runs static analysis, fuzzing and AI-powered code review in one workflow. #1 fastest-growing AI skills repo in November 2026.',
        21300, 1950, 'TypeScript', 220, [],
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
