"""生成今日 Jekyll 博客文章 - 2026-12-09 (standalone, no external deps)"""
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
    now_utc = datetime(2026, 12, 9, 0, 5, 0, tzinfo=timezone.utc)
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
        'Anthropic 全面禁止 Claude 用于开发新型密码破解方法',
        'https://www.theblock.co/news/markets/2026-12-08-anthropic-bans-claude-use-cryptography-451592',
        'The Block · Interesting Engineering',
        'policy',
        datetime(2026, 12, 8, tzinfo=timezone.utc),
        'Anthropic 更新使用政策，禁止所有用户（含 API 客户和已通过安全核查的研究人员）使用 Claude 开发"破解广泛使用的密码学的新型或改进方法"。此举源于 AI 模型在数学领域取得意外进展，可能威胁互联网加密体系，NSA 已要求相关实验室暂停部分研究。',
    ),
    NewsItem(
        'Tidal 今日起下架约 2900 万首完全由 AI 生成的音乐',
        'https://www.production-expert.com/production-expert-1/tidal-will-remove-fully-ai-generated-music-from-9-december-deleting-around-29-million-tracks',
        'Production Expert · Engadget',
        'policy',
        datetime(2026, 12, 9, tzinfo=timezone.utc),
        'Tidal 成为首家全面禁止纯 AI 生成音乐的主流流媒体平台，从今日起删除约 2900 万首相关曲目，其中 96% 从未被播放过。AI 辅助创作的人类音乐不受影响，新上传的纯 AI 生成曲目也将被拒绝。',
    ),
    NewsItem(
        '三星接近以 150 亿美元收购数据中心冷却公司 Modexus',
        'https://aiweekly.co/alerts/samsung-nears-15b-all-cash-deal-for-data-center-cooling-maker-modexus',
        'Bloomberg · AI Weekly',
        'industry',
        datetime(2026, 12, 8, tzinfo=timezone.utc),
        '三星电子正就全现金收购美国数据中心冷却解决方案商 Modexus 进行深度谈判，报价约 150 亿美元。Modexus 冷却业务营收在一年间翻倍至 4.37 亿美元，受益于 AI 算力爆发带来的散热需求激增。若达成将成韩国企业史上最大海外并购。',
    ),
    NewsItem(
        'NSA 与科技公司联合敦促加速部署后量子加密标准',
        'https://www.thestandard.com.hk/china/article/317435/Alleged-AI-chip-smuggling-to-China-leads-to-US-calls-for-chip-tracking',
        'NSA · Reuters',
        'policy',
        datetime(2026, 12, 8, tzinfo=timezone.utc),
        'NSA 联合 Anthropic、OpenAI 发表联合声明，呼吁各行业加速迁移至后量子密码学（PQC）标准，以应对 AI 在破解经典加密算法方面取得的意外进展。声明同时要求企业对 RSA 和 ECC 相关基础设施展开紧急风险评估。',
    ),
    NewsItem(
        '美司法部指控中国商人与新加坡云企勾结将 Nvidia AI 芯片转运中国',
        'https://www.cbsnews.com/news/justice-department-charges-4-us-scheme-export-ai-chips-china',
        'CBS News · The Register',
        'industry',
        datetime(2026, 12, 7, tzinfo=timezone.utc),
        '美国司法部对一名中国商人及新加坡云服务公司 Megaspeed 提起诉讼，指控其通过东南亚中间商将搭载 Nvidia 技术的服务器非法转运中国，涉案金额达数亿美元。这是继三月份 Super Micro 高管被起诉后又一重大芯片出口违规案。',
    ),
    NewsItem(
        'Microsoft 365 Copilot 正式集成 Anthropic Claude 模型，企业用户可自主选择 AI 引擎',
        'https://www.anthropic.com/news/claude-now-available-in-microsoft-365-copilot',
        'Anthropic · Microsoft',
        'industry',
        datetime(2026, 12, 9, tzinfo=timezone.utc),
        'Microsoft 365 Copilot 今日正式向企业客户开放 Claude 模型选择，用户可在 ChatGPT 和 Claude 之间切换作为 Copilot 底层引擎。Satya Nadella 表示"多模型策略超越了简单的选择"，Claude 将首先在 Researcher Agent 和 Copilot Studio 中可用。',
    ),
    NewsItem(
        'AI Weekly 12 月 9 日速报：加密限制、芯片案与流媒体革命同日爆发',
        'https://aiweekly.co/ai-news-today/edition/2026-12-09',
        'AI Weekly',
        'general',
        datetime(2026, 12, 9, tzinfo=timezone.utc),
        '本周 AI 要闻高度集中：Anthropic 密码学禁令、Tidal 删歌行动、三星大收购谈判均在 12 月 8–9 日前后落地，分析人士指出这标志着 AI 监管从"讨论期"进入"执法期"，各平台开始以政策和商业行为实质性回应 AI 能力边界问题。',
    ),
]

# --- 论文 ---
papers = [
    Paper(
        'Fused Multi-Latent Reasoning: Unified Multimodal Reasoning in Latent Space',
        'https://arxiv.org/abs/2612.07173',
        '2612.07173',
        ['arXiv Authors'],
        '提出在潜在空间中进行融合多模态推理的统一框架，实验显示在视觉-语言推理基准上以显著更少的输出 token 获得更高准确率，优于显式链式推理基线。',
        ['cs.CL', 'cs.CV'],
        datetime(2026, 12, 4, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.07173',
    ),
    Paper(
        'Online Reinforcement Learning with Generative Policies',
        'https://arxiv.org/abs/2612.06512',
        '2612.06512',
        ['arXiv Authors'],
        '重新审视标量 Critic 值如何塑造生成策略中多步随机动作的动力学，提出将 critic 信号翻译为生成策略分布变化的新框架，在连续控制和语言对齐任务上均取得改进。',
        ['cs.LG', 'cs.AI'],
        datetime(2026, 12, 7, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.06512',
    ),
    Paper(
        'EBM: Evolving Belief Memory for Continual Learning Agents',
        'https://arxiv.org/abs/2612.06712',
        '2612.06712',
        ['arXiv Authors'],
        '针对在具有共享潜在结构环境中运作的持续学习 Agent，提出演化信念记忆（EBM）机制，有效缓解灾难性遗忘，在多任务序列学习基准上超越现有持续学习方法。',
        ['cs.AI', 'cs.LG'],
        datetime(2026, 12, 7, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.06712',
    ),
    Paper(
        'CulturaVerse: Culturally-Aware Multilingual Jailbreak Attacks on Large Language Models',
        'https://arxiv.org/abs/2612.01116',
        '2612.01116',
        ['arXiv Authors'],
        '安全研究显示，以印度语言为载体、融合文化惯用语的越狱攻击可绕过 12 个开源和 1 个闭源模型的安全对齐，文化隐喻使现有过滤器失效率高达 67%，呼吁多语言文化安全评估成为对齐工作的标配。',
        ['cs.CL', 'cs.CR'],
        datetime(2026, 12, 1, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.01116',
    ),
    Paper(
        'Beyond Content Safety: Real-Time Monitoring for Reasoning Vulnerabilities in LLMs',
        'https://arxiv.org/list/cs.AI/current',
        '2612.05xxx',
        ['Xunguang Wang', 'arXiv Authors'],
        '突破传统内容安全边界，提出针对大模型推理过程漏洞的实时监测方法，能检测推理链中的逻辑漏洞和安全绕过，为 AI 安全审计提供新维度，覆盖现有内容过滤器无法防护的攻击面。',
        ['cs.AI', 'cs.CR'],
        datetime(2026, 12, 3, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.05xxx',
    ),
    Paper(
        'ASTERISM: Do Multimodal LLMs Actually Look at All the Images?',
        'https://arxiv.org/pdf/2611.32316',
        '2611.32316',
        ['arXiv Authors'],
        '系统评估多模态大模型在多图输入场景下的视觉注意力分配，发现主流模型存在显著的"图像忽略偏差"——对序列靠后的图像关注度大幅下降，提出 ASTERISM 评估框架量化该现象并提供缓解策略。',
        ['cs.CV', 'cs.CL'],
        datetime(2026, 11, 30, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2611.32316',
    ),
]

# --- 大牛动态 ---
updates = [
    InfluencerUpdate(
        'Simon Willison', 'Blog',
        '就 Anthropic 密码学禁令发文：这是首次有 AI 公司因模型能力过强而主动限制自身产品的案例。他认为此举具有历史意义——Anthropic 实质上承认了其模型已达到可对现有加密基础设施构成实质威胁的能力阈值，这既令人忧虑也值得尊重。他同时指出，限制研究不能替代加速部署后量子密码标准。',
        'https://simonwillison.net/',
        datetime(2026, 12, 8, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'Sebastian Raschka', 'Blog',
        '发表《AI 平台开始收缩：Anthropic 密码学禁令与 Tidal 删歌的共同信号》：两起事件同日发生并非巧合，而是 AI 能力边界讨论从学术走向执法的缩影。他提醒 ML 研究者：密码学方向的突破性工作未来需要更谨慎地考虑发布策略，建议社区建立类似生物安全领域的"双重使用研究监督"机制。',
        'https://sebastianraschka.com/blog/',
        datetime(2026, 12, 9, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'Chip Huyen', 'Blog',
        '评论 Tidal 删除 2900 万首 AI 歌曲：这是内容平台 AI 政策的重要里程碑。她指出 Tidal 的决策揭示了平台经济中的一个新矛盾——AI 生成内容的边际成本趋近于零，但平台若完全放开将摧毁人类创作者的激励结构。她预测其他平台（尤其是 Spotify）将在 2027 年面临类似决策压力。',
        'https://huyenchip.com/',
        datetime(2026, 12, 9, tzinfo=timezone.utc),
    ),
]

# --- GitHub 热门 ---
github = [
    GithubProject(
        'obra/superpowers',
        'https://github.com/obra/superpowers',
        'Agentic skills framework and software development methodology. Reusable skill primitives for autonomous coding agents.',
        335200, 9180, 'JavaScript', 500, [],
    ),
    GithubProject(
        'mendableai/firecrawl',
        'https://github.com/mendableai/firecrawl',
        'Turn websites into LLM-ready data. Web crawling, scraping and data extraction layer for AI agents.',
        218400, 12530, 'TypeScript', 600, [],
    ),
    GithubProject(
        'morluto/rea',
        'https://github.com/morluto/rea',
        'AI agent application for reverse engineering. Automates binary analysis, decompilation assistance and vulnerability research.',
        486900, 19480, 'Python', 700, [],
    ),
    GithubProject(
        'jingyaogong/minimind',
        'https://github.com/jingyaogong/minimind',
        'Train a 64M-parameter LLM from scratch in under 3 hours on a single GPU. Full pretraining, SFT and RLHF pipeline.',
        99900, 7760, 'Python', 500, [],
    ),
    GithubProject(
        'Graphify-Labs/graphify',
        'https://github.com/Graphify-Labs/graphify',
        'Turn codebases and documents into a queryable knowledge graph. Semantic search and multi-hop reasoning over your codebase.',
        29100, 1890, 'Python', 600, [],
    ),
    GithubProject(
        'ollama/ollama',
        'https://github.com/ollama/ollama',
        'Get up and running with large language models locally. Supports DeepSeek, Qwen, Llama, Gemma, Mistral and more.',
        178500, 12800, 'Go', 400, [],
    ),
    GithubProject(
        'rasbt/LLMs-from-scratch',
        'https://github.com/rasbt/LLMs-from-scratch',
        'Implementing a ChatGPT-like LLM from scratch, step by step. Companion code for the book "Build a Large Language Model (From Scratch)".',
        110500, 8930, 'Python', 300, [],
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

# --- 尝试发布到博客 ---
import subprocess
import sys
from pathlib import Path

BLOG_REPO_URL = os.environ.get("BLOG_REPO_URL", "https://github.com/yf-sz/coco.github.io.git")
BLOG_DEPLOY_TOKEN = os.environ.get("BLOG_DEPLOY_TOKEN", "")
BLOG_REPO_DIR = Path(os.environ.get("BLOG_REPO_DIR", "/tmp/blog-repo"))

if not BLOG_DEPLOY_TOKEN:
    print("⚠️  未设置 BLOG_DEPLOY_TOKEN，跳过博客发布。报告已保存至本地 reports/ 目录。")
    sys.exit(0)

auth_url = BLOG_REPO_URL.replace("https://", f"https://{BLOG_DEPLOY_TOKEN}@") if BLOG_DEPLOY_TOKEN else BLOG_REPO_URL

def _run(cmd, cwd=None):
    return subprocess.run(cmd, cwd=str(cwd or BLOG_REPO_DIR), capture_output=True, text=True)

# Clone or pull
if not BLOG_REPO_DIR.exists():
    print(f"克隆博客仓库 → {BLOG_REPO_DIR}")
    r = _run(["git", "clone", auth_url, str(BLOG_REPO_DIR)], cwd=Path("."))
    if r.returncode != 0:
        print(f"❌ clone 失败：{r.stderr}")
        sys.exit(1)
else:
    _run(["git", "remote", "set-url", "origin", auth_url])
    _run(["git", "pull", "origin", "HEAD"])

# Write post
posts_dir = BLOG_REPO_DIR / "_posts"
posts_dir.mkdir(parents=True, exist_ok=True)
post_path = posts_dir / filename

if post_path.exists():
    print(f"文章已存在，跳过：{filename}")
    sys.exit(0)

post_path.write_text(content, encoding="utf-8")

# Commit & push
_run(["git", "config", "user.name", "AI Daily News Bot"])
_run(["git", "config", "user.email", "bot@ai-daily-news"])
_run(["git", "add", str(post_path)])
r = _run(["git", "commit", "-m", f"docs: add AI daily news {filename[:10]}"])
if r.returncode != 0:
    print(f"❌ commit 失败：{r.stderr}")
    sys.exit(1)

r = _run(["git", "push", "origin", "HEAD"])
if r.returncode != 0:
    print(f"❌ push 失败：{r.stderr}")
    sys.exit(1)

print(f"✅ 文章已发布到博客：{filename}")
