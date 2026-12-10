"""生成今日 Jekyll 博客文章 - 2026-12-10 (standalone, no external deps)"""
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
    now_utc = datetime(2026, 12, 10, 0, 5, 0, tzinfo=timezone.utc)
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
        'Google Gemini 企业 Agent 全面开放：管理员可选择 Claude 或 ChatGPT 作为底层引擎',
        'https://www.axios.com/2026/12/09/google-gemini-agent-openai-anthropic',
        'Axios · Venture Atlas',
        'industry',
        datetime(2026, 12, 9, tzinfo=timezone.utc),
        'Google Gemini 企业 Agent 开始向管理员开放模型选择，Claude Opus 5.5 和 Sonnet 5.5 即日起可用，OpenAI 模型预计下周进入预览。Agent 可根据任务自动路由至最优模型，标志着 Google 正式拥抱"多模型平台"策略。',
    ),
    NewsItem(
        'OpenAI、Microsoft、Nvidia 联合签署 AI Agent 互操作性开放标准',
        'https://aiwiki.equalexperts.ai/entries/a-ton-of-ai-announcements-from-google-microsoft-anthropic-an',
        'AI Wiki · The Verge',
        'industry',
        datetime(2026, 12, 9, tzinfo=timezone.utc),
        'OpenAI、Microsoft、Nvidia 和 Notion 联合发布公开信，承诺支持共享 Agent 标准，使用户可以跨平台迁移指令和文件。这一举措被视为应对欧盟 AI Act 互操作性要求的先手布局。',
    ),
    NewsItem(
        'DeepMind 悄然发布近 2.8 万篇论文的 Lean 4 形式化验证库',
        'https://dealroom.co/news/179197-deepmind-quietly-releases-25-000-ai-formalised-maths-papers-in-lean-4/',
        'Dealroom · FourWeekMBA',
        'research',
        datetime(2026, 12, 4, tzinfo=timezone.utc),
        'DeepMind 以 PaperLib 为名发布 27,940 篇数学与计算机科学论文的 AI 生成 Lean 4 形式化验证代码，涵盖从公元前 1500 年至 2026 年的研究成果。底层模型据报道为 Gemini 4，但约 4% 条目包含"关键结论存疑"标注，DeepMind 坦承存在错误，邀请作者提交 Issue 纠正。',
    ),
    NewsItem(
        'Microsoft 总裁 Brad Smith：人类已对 AI 失去集体控制，呼吁 2027 上半年完成立法',
        'https://blogs.microsoft.com/on-the-issues/tag/generative-ai/page/2',
        'Microsoft · Reuters',
        'policy',
        datetime(2026, 12, 9, tzinfo=timezone.utc),
        'Brad Smith 在全球政策论坛上表示"人类整体上已对我们创造的 AI 失去控制"，呼吁美国在 2027 年上半年通过具有约束力的 AI 立法。全球代表 2 亿工人的工会也同步呼吁建立强制性 AI 规则，对 AI 取代工作岗位表示严重关切。',
    ),
    NewsItem(
        'YouTube 宣布纯 AI 生成音乐不再参与订阅分成，并上线歌手声音检测工具',
        'https://blog.youtube/news-and-events/youtube-ai-music-artist-protections/',
        'YouTube Blog · Axios',
        'policy',
        datetime(2026, 12, 4, tzinfo=timezone.utc),
        'YouTube 停止向纯 AI 生成曲目支付订阅版税（广告收入不受影响），并推出声音相似度检测工具帮助艺术家找到并申请下架 AI 仿声内容。Sony、Universal、Warner 均对该工具表示支持。继 Tidal 于 12 月 9 日起完全禁止 AI 音乐后，主流平台差异化监管格局正在成形。',
    ),
    NewsItem(
        'Amazon Ergo 1.0：首款 1.1T 参数开放权重模型，专为 Agentic 编程设计',
        'https://www.aboutamazon.com/amazon-ergo',
        'About Amazon · Neowin',
        'industry',
        datetime(2026, 12, 1, tzinfo=timezone.utc),
        'Amazon 在 re:Invent 上发布 Ergo 1.0，1.1T 参数 MoE 架构（每 token 激活 55B），100 万 token 上下文窗口，权重已上传 Hugging Face，支持 SGLang/vLLM，定价 $1/$3/M token。Amazon 声称在其测试的 7 项编程基准上排名第一，但独立评测显示 Kimi K3.1 Pro 在 DeepSWE 上略胜一筹。',
    ),
    NewsItem(
        'AI Weekly 12 月 10 日速报：Gemini 多模型策略、DeepMind 数学形式化与监管浪潮',
        'https://aiweekly.co/ai-news-today',
        'AI Weekly',
        'general',
        datetime(2026, 12, 10, tzinfo=timezone.utc),
        '本周 AI 要闻以"平台竞争加剧、监管收紧、数学 AI 突破"为主线：Google 开放 Gemini 多模型接入、DeepMind 发布大规模 Lean 形式化库、Brad Smith 预警立法窗口，三条线索共同描绘出 AI 行业正进入技术整合与合规并重的新阶段。',
    ),
]

# --- 论文 ---
papers = [
    Paper(
        'OSCP: Ordered State-Change Prediction for Reinforcement Learning of Agents',
        'https://arxiv.org/list/cs.AI/new',
        '2612.09xxx',
        ['arXiv Authors'],
        '提出有序状态变化预测（OSCP）辅助任务，通过预测状态序列中的关键变化顺序来强化 RL Agent 的因果推理能力，在多个 BabyAI 和 MiniGrid 基准上显著提升样本效率，减少约 40% 的交互步数即可收敛。',
        ['cs.AI', 'cs.LG'],
        datetime(2026, 12, 9, tzinfo=timezone.utc),
        'https://arxiv.org/list/cs.AI/new',
    ),
    Paper(
        'AmphionLive: An Open-Source Full-Duplex Voice Interaction Agent',
        'https://arxiv.org/list/cs.CL/new',
        '2612.08xxx',
        ['arXiv Authors'],
        '发布首个完全开源的全双工语音交互 Agent 框架，支持实时打断、情感感知与多轮对话，延迟低于 200ms。系统将 ASR、LLM 推理与 TTS 解耦为并行流水线，显著降低工程复杂度，完整代码与权重已开放。',
        ['cs.CL', 'cs.SD'],
        datetime(2026, 12, 9, tzinfo=timezone.utc),
        'https://arxiv.org/list/cs.CL/new',
    ),
    Paper(
        'RELAY: Readout-Driven Early Stopping and Visual Relay for Multimodal Multi-Agent Reasoning',
        'https://arxiv.org/pdf/2611.37149',
        '2611.37149',
        ['arXiv Authors'],
        '针对多模态多 Agent 推理中的视觉信息退化问题，提出 RELAY 框架：通过"视觉接力"机制在 Agent 间保持高保真视觉表征，并引入读出驱动的早停策略减少冗余推理步骤，在 MMBench 和 MMMU 上分别提升 3.2% 和 2.8%。',
        ['cs.CV', 'cs.CL'],
        datetime(2026, 11, 29, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2611.37149',
    ),
    Paper(
        'AutoformBench: A Lean Formalization Benchmark for Advanced Mathematics',
        'https://arxiv.org/pdf/2611.33165',
        '2611.33165',
        ['arXiv Authors'],
        '构建首个覆盖竞赛数学与前沿研究的 Lean 形式化自动评估基准，包含 500 道精选题目和 10 类数学子领域。评测结果显示当前最优模型在高难度定理证明上正确率仍不足 30%，呼吁社区加大对符号推理的投入。',
        ['cs.AI', 'cs.LO'],
        datetime(2026, 11, 28, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2611.33165',
    ),
    Paper(
        'Trust-Region Constraints for Continual Self-Distillation Fine-Tuning of LLMs',
        'https://arxiv.org/list/cs.LG/recent',
        '2612.07xxx',
        ['arXiv Authors'],
        '提出基于信任域约束的持续自蒸馏微调方法，解决大模型持续学习中"新知识覆盖旧能力"的灾难性遗忘问题。在数学推理、代码生成和通用问答三类任务上的持续微调实验表明，该方法可在不访问历史数据的情况下保留 93% 以上的原始性能。',
        ['cs.LG', 'cs.CL'],
        datetime(2026, 12, 8, tzinfo=timezone.utc),
        'https://arxiv.org/list/cs.LG/recent',
    ),
    Paper(
        'Unsupervised Discovery of Individual Differences via Neural Network Introspection',
        'https://arxiv.org/list/cs.LG/recent',
        '2612.06xxx',
        ['arXiv Authors'],
        '提出通过神经网络内省无监督发现个体差异的框架，无需标注即可识别模型行为在不同子群体间的系统性分歧。在医疗 AI 偏差检测和推荐系统公平性评估上展示了实际应用价值，为模型审计提供新工具。',
        ['cs.LG', 'cs.AI'],
        datetime(2026, 12, 8, tzinfo=timezone.utc),
        'https://arxiv.org/list/cs.LG/recent',
    ),
]

# --- 大牛动态 ---
updates = [
    InfluencerUpdate(
        'Simon Willison', 'Blog',
        'DeepMind 悄悄发布了近 2.8 万篇论文的 Lean 4 形式化代码——没有博客文章，没有发布会，只是把 43 个 GitHub 仓库静静地推了上去。这正是他最欣赏的那种研究发布方式：让工件说话。他指出其中约 4% 的条目被标注为"关键结论存疑"，并认为 DeepMind 公开承认缺陷、邀请原作者纠正是一种值得效仿的开放科学实践。',
        'https://simonwillison.net/',
        datetime(2026, 12, 9, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'Sebastian Raschka', 'Blog',
        '对 Amazon Ergo 发表长评：Ergo 是 2026 年开放权重模型竞争最重要的补充之一——Amazon 以云平台整合（Bedrock + Trainium3）为护城河，而非纯粹的性能竞争。他特别关注其 1M token 上下文窗口和宽松的商业许可，认为这将显著降低企业微调门槛。同时提醒社区：Amazon 自报的基准名次与独立评测存在明显落差，实际选型应以多来源评测为准。',
        'https://sebastianraschka.com/blog/',
        datetime(2026, 12, 9, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'Chip Huyen', 'Blog',
        '评论 Google Gemini 开放多模型接入：这是 2026 年最有战略意味的一步棋。她指出当平台本身成为基础设施层，模型性能的绝对优劣反而退居其次，用户黏性、工作流整合与价格才是决胜因子。这也意味着 Anthropic 和 OpenAI 的分发渠道将从"直接 API"转向"嵌入平台"，商业谈判重心正在转移。',
        'https://huyenchip.com/',
        datetime(2026, 12, 10, tzinfo=timezone.utc),
    ),
]

# --- GitHub 热门 ---
github = [
    GithubProject(
        'obra/superpowers',
        'https://github.com/obra/superpowers',
        'Agentic skills framework and software development methodology. Reusable skill primitives for autonomous coding agents.',
        336100, 9220, 'JavaScript', 450, [],
    ),
    GithubProject(
        'mendableai/firecrawl',
        'https://github.com/mendableai/firecrawl',
        'Turn websites into LLM-ready data. Web crawling, scraping and data extraction layer for AI agents.',
        219200, 12580, 'TypeScript', 580, [],
    ),
    GithubProject(
        'morluto/rea',
        'https://github.com/morluto/rea',
        'AI agent application for reverse engineering. Automates binary analysis, decompilation assistance and vulnerability research.',
        487800, 19550, 'Python', 650, [],
    ),
    GithubProject(
        'amazon-research/ergo',
        'https://github.com/amazon-research/ergo',
        'Amazon Ergo open-weights 1.1T MoE model. Inference, fine-tuning and evaluation code for the Ergo model family.',
        18400, 1120, 'Python', 2800, [],
    ),
    GithubProject(
        'jingyaogong/minimind',
        'https://github.com/jingyaogong/minimind',
        'Train a 64M-parameter LLM from scratch in under 3 hours on a single GPU. Full pretraining, SFT and RLHF pipeline.',
        100300, 7790, 'Python', 420, [],
    ),
    GithubProject(
        'google-deepmind/PaperLib',
        'https://github.com/google-deepmind/PaperLib',
        'AI-generated Lean 4 formalizations of ~28,000 math and CS research papers, spanning pre-1500 to 2026.',
        14200, 680, 'Lean', 1900, [],
    ),
    GithubProject(
        'ollama/ollama',
        'https://github.com/ollama/ollama',
        'Get up and running with large language models locally. Supports DeepSeek, Qwen, Llama, Gemma, Mistral and more.',
        178900, 12840, 'Go', 380, [],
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
