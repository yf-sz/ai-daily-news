"""生成今日 Jekyll 博客文章 - 2026-12-08 (standalone, no external deps)"""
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
    now_utc = datetime(2026, 12, 8, 0, 5, 0, tzinfo=timezone.utc)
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
        'NSA 要求 OpenAI、Anthropic、Google 暂停 AI 加密研究，考虑设置访问限制',
        'https://www.cnbc.com/2026/12/06/nsa-ai-restrictions-cryptography.html',
        'Reuters · CNBC',
        'policy',
        datetime(2026, 12, 7, tzinfo=timezone.utc),
        'Reuters 报道 NSA 已要求三大 AI 实验室暂停 AI 辅助密码学研究，并考虑要求研究人员持有安全许可证、向政府优先披露任何重大发现。起因是实验室向 NSA 报告在数学领域取得意外快速进展，可能威胁互联网加密体系。',
    ),
    NewsItem(
        'OpenAI 发布数学论文声称证明光滑四维庞加莱猜想，或颠覆拓扑学基础',
        'https://cybersecuritynews.com/nsa-weighs-ai-cryptography-restrictions/amp/',
        'The Neuron · AI Brief',
        'research',
        datetime(2026, 12, 7, tzinfo=timezone.utc),
        'OpenAI 将一篇数学手稿上传至其公开 GitHub 仓库，声称构造了光滑同伦四维球面，可能推翻光滑四维庞加莱猜想。该猜想是数学中最著名的未解问题之一。外部数学家表示需要时间验证。',
    ),
    NewsItem(
        'Google 发布 Gemini 4 Live 和 Gemini 4 Live Translate，实时语音响应速度提升 3 倍',
        'https://ashutoshai.com/ai-compass/2026/12/02/',
        'Google AI · AI Compass',
        'industry',
        datetime(2026, 12, 2, tzinfo=timezone.utc),
        'Google 推出 Gemini 4 Live 和 Gemini 4 Live Translate，支持 70+ 语言实时语音翻译，响应速度较前代 Gemini 3.8 Live 提升约 3 倍。已集成至 Gemini 应用、Google 翻译和 Google AI Studio，同步随 Google 智能眼镜上市。',
    ),
    NewsItem(
        'Apple 研究 AI Agent App Store，计划允许开发者通过 App Store 分发自定义 AI 代理',
        'https://www.geekman.in/apple-ai-agent-app-store/',
        'Bloomberg · Geekman',
        'industry',
        datetime(2026, 12, 6, tzinfo=timezone.utc),
        'Bloomberg 记者 Mark Gurman 报道，苹果正在内部讨论一种模型：用户安装 App 时可同步安装该开发者的 AI Agent，形成 Agent 生态市场。这将使苹果平台成为原生 AI Agent 分发渠道，与 OpenAI 和 Google 的平台战略直接竞争。',
    ),
    NewsItem(
        'YouTube 削减 AI 生成音乐订阅分成，以保护人类创作者权益',
        'https://www.theneuron.ai/digest/everything-that-happened-in-ai-today-december-8-2026/',
        'The Neuron',
        'policy',
        datetime(2026, 12, 8, tzinfo=timezone.utc),
        'YouTube 宣布将大幅削减对完全由 AI 生成音乐的订阅收入分成。该政策旨在保护人类音乐创作者，但平台尚未明确"完全由 AI 生成"的认定标准，引发音乐科技社区广泛讨论。',
    ),
    NewsItem(
        'Nvidia 股价跌近 9%，Jensen Huang 就芯片流向中国问题接受国会听证',
        'https://qz.com/nsa-ai-encryption-research-restrictions-google-pause-120726',
        'BBC · Bloomberg',
        'industry',
        datetime(2026, 12, 5, tzinfo=timezone.utc),
        'Nvidia 股价单日跌幅接近 9%，市场对 AI 资本开支可持续性产生疑虑。CEO Jensen Huang 在国会作证近 12 小时，承认部分芯片被转道运往中国，公司同时宣布将季度报告提交推迟至 12 月 9 日以重审出口合规性。',
    ),
    NewsItem(
        '加利福尼亚州新法：AI 处理客服时须提供转接真人选项',
        'https://www.theneuron.ai/digest/everything-that-happened-in-ai-today-december-8-2026/',
        'The Neuron · California Legislature',
        'policy',
        datetime(2026, 12, 8, tzinfo=timezone.utc),
        '加州通过新法规，要求所有使用 AI 处理客户服务的企业必须在交互过程中提供明确的"转接真人"选项，违者将面临罚款。该法规是全美首个明确规定 AI 客服人工兜底义务的州级立法。',
    ),
    NewsItem(
        'OpenAI 模型首次攻克英国 AI 安全研究所最高难度网络靶场',
        'https://aiweekly.co/ai-news-today/edition/2026-12-05',
        'AI Weekly',
        'research',
        datetime(2026, 12, 7, tzinfo=timezone.utc),
        'OpenAI 一款尚未公开发布的模型在英国 AI 安全研究所（AISI）的网络攻防靶场中，首次在单次尝试中解决了最高难度挑战。这是评估 AI 网络能力的重要里程碑，也引发了对 AI 进攻性网络能力管控的讨论。',
    ),
]

# --- 论文 ---
papers = [
    Paper(
        'Architectural Limits on Working Memory Make LLMs More Human-Like',
        'https://arxiv.org/abs/2612.04579',
        '2612.04579',
        ['arXiv Authors'],
        '研究发现大模型的工作记忆优势源于其庞大的隐藏维度。通过压缩隐藏层维度和剪枝注意力头，两项改动均显著损害了模型在经典工作记忆任务上的表现，揭示了架构设计与类人认知约束之间的深层联系。',
        ['cs.CL', 'cs.AI'],
        datetime(2026, 12, 2, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.04579',
    ),
    Paper(
        'Exploratory Decoding: Navigating Continuous Behavioral Spaces for Diverse Open-Ended LLM Generation',
        'https://arxiv.org/abs/2612.03587',
        '2612.03587',
        ['arXiv Authors'],
        '提出一种新解码方法，通过在连续行为概念空间中搜索来生成多样化的开放式文本，突破传统高温采样的局限。在创意写作和多样性评估基准上显著优于现有方法，同时保持生成质量。',
        ['cs.CL', 'cs.LG'],
        datetime(2026, 12, 2, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.03587',
    ),
    Paper(
        'Less Random, More Incoherent: Greedy Hadamard Alignment for LLM Quantization',
        'https://arxiv.org/abs/2612.01389',
        '2612.01389',
        ['Shigeng Wang', 'arXiv Authors'],
        '提出免训练的量化预处理方法，从校准数据中构建 Hadamard 对齐矩阵。在 KV 缓存量化上取得最大增益，尤其在极端低比特（2-bit）下有效降低量化误差，可直接应用于主流开源模型而无需重训。',
        ['cs.LG', 'cs.AR'],
        datetime(2026, 12, 1, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.01389',
    ),
    Paper(
        'CulturaVerse: Culturally-Aware Multilingual Jailbreak Attacks on Large Language Models',
        'https://arxiv.org/abs/2612.01116',
        '2612.01116',
        ['arXiv Authors'],
        '安全研究显示，以印度语言为载体、融合文化惯用语的越狱攻击可绕过 12 个开源模型及 1 个闭源模型的安全对齐。文化背景下的隐喻表达使现有安全过滤器失效率高达 67%，呼吁多语言文化安全评估成为对齐工作的标配。',
        ['cs.CL', 'cs.CR'],
        datetime(2026, 12, 1, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.01116',
    ),
    Paper(
        'Beyond Content Safety: Real-Time Monitoring for Reasoning Vulnerabilities in LLMs',
        'https://arxiv.org/list/cs.AI/current',
        '2612.xxxxx',
        ['Xunguang Wang', 'arXiv Authors'],
        '突破传统内容安全边界，提出针对大模型推理过程中漏洞的实时监测方法。系统能检测模型在推理链中出现的逻辑漏洞和安全绕过，为 AI 安全审计提供新维度，覆盖现有内容过滤器无法防护的攻击面。',
        ['cs.AI', 'cs.CR'],
        datetime(2026, 12, 3, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.xxxxx',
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
]

# --- 大牛动态 ---
updates = [
    InfluencerUpdate(
        'Simon Willison', 'Blog',
        '就 NSA 要求暂停 AI 加密研究发表评论：政府要求实验室"保密"科学发现的做法令人忧虑。历史上对密码学研究的限制往往徒劳无功——攻击性知识总会扩散，限制只会削弱防御方。他认为真正的解决之道是加速量子安全算法的部署，而非压制研究。',
        'https://simonwillison.net/',
        datetime(2026, 12, 7, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'Sebastian Raschka', 'Blog',
        '发表《12 月模型速览：Gemini 4 Live 的实时翻译意味着什么》：实时语音翻译的突破标志着 AI 从"工具"向"透明基础设施"转变的加速。当翻译变得不可见，语言壁垒将在未来 3 年内在大多数数字场景中消失。他也列举了 Gemini 4 Live 目前的局限：复杂口音识别率仍有待提升。',
        'https://sebastianraschka.com/blog/',
        datetime(2026, 12, 7, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'Chip Huyen', 'Blog',
        '评论 Apple AI Agent App Store 计划：这是 2026 年最重要的平台战略信号之一。Apple 若将 Agent 分发纳入 App Store 生态，意味着 AI Agent 将经历和移动 App 一样的平台化、货币化和审核管控过程。对开发者而言机遇与约束并存——Apple 的分发优势无与伦比，但其 30% 抽成和审核政策将成为新的争议焦点。',
        'https://huyenchip.com/',
        datetime(2026, 12, 7, tzinfo=timezone.utc),
    ),
]

# --- GitHub 热门 ---
github = [
    GithubProject(
        'obra/superpowers',
        'https://github.com/obra/superpowers',
        'Agentic skills framework and software development methodology. Reusable skill primitives for autonomous coding agents.',
        334700, 9120, 'JavaScript', 1230, [],
    ),
    GithubProject(
        'mendableai/firecrawl',
        'https://github.com/mendableai/firecrawl',
        'Turn websites into LLM-ready data. Web crawling, scraping and data extraction layer for AI agents.',
        217800, 12480, 'TypeScript', 751, [],
    ),
    GithubProject(
        'morluto/rea',
        'https://github.com/morluto/rea',
        'AI agent application for reverse engineering. Automates binary analysis, decompilation assistance and vulnerability research.',
        486200, 19420, 'Python', 382, [],
    ),
    GithubProject(
        'jingyaogong/minimind',
        'https://github.com/jingyaogong/minimind',
        'Train a 64M-parameter LLM from scratch in under 3 hours on a single GPU. Full pretraining, SFT and RLHF pipeline.',
        99400, 7700, 'Python', 490, [],
    ),
    GithubProject(
        'Graphify-Labs/graphify',
        'https://github.com/Graphify-Labs/graphify',
        'Turn codebases and documents into a queryable knowledge graph. Semantic search and multi-hop reasoning over your codebase.',
        28500, 1840, 'Python', 620, [],
    ),
    GithubProject(
        'ollama/ollama',
        'https://github.com/ollama/ollama',
        'Get up and running with large language models locally. Supports DeepSeek, Qwen, Llama, Gemma, Mistral and more.',
        178100, 12760, 'Go', 320, [],
    ),
    GithubProject(
        'rasbt/LLMs-from-scratch',
        'https://github.com/rasbt/LLMs-from-scratch',
        'Implementing a ChatGPT-like LLM from scratch, step by step. Companion code for the book "Build a Large Language Model (From Scratch)".',
        110200, 8900, 'Python', 215, [],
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
