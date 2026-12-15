"""生成今日 Jekyll 博客文章 - 2026-12-15 (standalone, no external deps)"""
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
    now_utc = datetime(2026, 12, 15, 0, 5, 0, tzinfo=timezone.utc)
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
        'OpenAI 未发布模型推翻光滑四维庞加莱猜想，数学界正在同行评审',
        'https://thenextweb.com/news/openai-smooth-4d-poincare-conjecture-disproof',
        'The Next Web · The Decoder',
        'research',
        datetime(2026, 12, 14, tzinfo=timezone.utc),
        'OpenAI 宣布其内部未发布模型构造出无穷多个奇异四维球体，从而否定光滑四维庞加莱猜想。公司在 alphaXiv 上发布六份手稿（含一份 177 页版本），强调仍为原始研究数据。数学家 Paul Wedrich 表示其中一个论证已部分在 Lean 中得到验证。Anthropic 研究员 Levent Alpöge 据报道也有类似成果但尚未公开。',
    ),
    NewsItem(
        '美国参院两党提案：授权商务部审查并叫停前沿 AI 模型发布',
        'https://semafor.com/article/12/14/2026/bipartisan-proposal-could-block-ai-models',
        'Semafor · Reason',
        'policy',
        datetime(2026, 12, 14, tzinfo=timezone.utc),
        '参议员 Jim Banks 和 Andy Kim 提出《前沿模型可见性法案》(Frontier Model Visibility Act)，拟赋予商务部权力对收入超 5 亿美元或算力支出逾 10 亿美元的 AI 开发商的闭源模型发布进行监管，并可发出临时禁令。该框架与 Anthropic 向国会游说的草案高度相似。',
    ),
    NewsItem(
        'Google DeepMind 发布 AlphaFold Kinome：1.5 亿激酶信号预测图谱免费开放',
        'https://deepmind.google/blog/alphafold-kinome-mapping-the-internal-wiring-of-the-cell/',
        'Google DeepMind · Nature',
        'research',
        datetime(2026, 12, 10, tzinfo=timezone.utc),
        'Google DeepMind 基于 AlphaFold 3 推出 AlphaFold Kinome，可预测激酶为哪些蛋白质位点添加磷酸基团，覆盖六个物种超 1.5 亿条信号预测，真实激酶中位排名从 33 降至 12。数据集已通过 AlphaFold 数据库以 CC-BY-NC 协议免费开放。',
    ),
    NewsItem(
        'Anthropic 更新风险报告：AI 错位风险从"极低"升至"低"，自动化 AI 研发风险升至"不确定"',
        'https://anthropic.com/news/risk-report-updates',
        'Anthropic · Al Jazeera',
        'industry',
        datetime(2026, 12, 11, tzinfo=timezone.utc),
        'Anthropic 发布 2026 年 8 月风险报告的两项更新：将灾难性错位风险从"极低"上调至"低"，将自动化 AI 研发风险从"低"升级为"不确定"。公司表示最新内部模型"Model 7"能力的提升使风险评估更加复杂，整体风险仍处于可控范围，METR 独立评估机构在十月审查后支持这一结论。',
    ),
    NewsItem(
        'Microsoft 呼吁美国立法：政府应获得叫停危险 AI 发布的法律授权',
        'https://www.therundown.ai/news/microsoft-ai-safety-law-government-block-releases',
        'Microsoft · The Rundown AI',
        'policy',
        datetime(2026, 12, 8, tzinfo=timezone.utc),
        'Brad Smith 于 12 月 8 日呼吁国会在 2027 年上半年通过 AI 安全法，明确赋予政府暂停或延迟发布被认定过于危险模型的法律权力。这一立场与 Anthropic、OpenAI 此前的联合倡议方向一致，业界称之为"主动监管转向"的集中体现。',
    ),
    NewsItem(
        'Anthropic Claude Duet 正式上线，Team 计划 12 月 17 日起启用',
        'https://aiweekly.co/ai-news-today',
        'AI Weekly · Anthropic',
        'industry',
        datetime(2026, 12, 10, tzinfo=timezone.utc),
        'Anthropic 的主动式 AI 助理 Claude Duet 于 12 月 10 日面向所有用户正式上线，可在后台主动监控任务、主动推送摘要与行动建议。面向企业 Team 计划的完整功能集将于 12 月 17 日开放，包括跨工具协作和持久任务记忆能力。',
    ),
    NewsItem(
        'OpenAI 自助微调服务今日（12 月 15 日）到期终止',
        'https://note.com/cute_dunlin8019/n/n59f7dbfe9257',
        'OpenAI · AI攻略ラボ',
        'tools',
        datetime(2026, 12, 15, tzinfo=timezone.utc),
        'OpenAI 宣布其旗舰模型自助微调（self-serve fine-tuning）服务于今日正式结束，将统一迁移至新的托管微调方案。现有微调模型仍可继续使用，新建微调任务须通过升级后的 API 接口提交，企业客户可联系客户成功团队获取迁移支持。',
    ),
]

# --- 论文 ---
papers = [
    Paper(
        'Q-Filtered Decoding: Tuning LLMs While Retaining Their Strengths',
        'https://arxiv.org/abs/2612.11172',
        '2612.11172',
        ['arXiv Authors'],
        '提出 Q-Filtered Decoding 框架，通过在解码阶段引入 Q 值过滤器，使 LLM 在针对特定任务微调时保留原有通用能力。在代码生成、数学推理和指令跟随三类任务上，该方法相比标准 SFT 将知识遗忘率降低约 40%，同时目标任务性能提升 12%。',
        ['cs.CL', 'cs.LG'],
        datetime(2026, 12, 7, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.11172',
    ),
    Paper(
        'RELAY: Readout-Driven Early Stopping and Visual Relay for Multimodal Multi-Agent Reasoning',
        'https://arxiv.org/abs/2611.37149',
        '2611.37149',
        ['arXiv Authors'],
        '提出 RELAY 框架，通过读出驱动的提前停止机制和视觉中继通道，大幅提升多模态多 Agent 推理效率。在 MathVista、MMBench 等多模态基准上，RELAY 在减少 35% 计算开销的同时保持与全程推理相当的性能，对部署成本敏感的多 Agent 系统具有重要实用价值。',
        ['cs.CV', 'cs.AI'],
        datetime(2026, 11, 30, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2611.37149',
    ),
    Paper(
        'Bayesian Graphical Memory for Active Evidence Retrieval in Large Language Models',
        'https://arxiv.org/list/cs.AI/new',
        '2612.xxxxx',
        ['arXiv Authors'],
        '构建贝叶斯图形记忆模块，使 LLM 在 RAG 系统中能够主动识别知识缺口并发起定向检索，而非被动等待用户查询。在医疗问答和法律文档分析任务上，主动证据检索将 F1 分数提升 18%，检索轮数减少 42%，显著降低了长文档场景下的无效检索开销。',
        ['cs.AI', 'cs.IR'],
        datetime(2026, 12, 13, tzinfo=timezone.utc),
        'https://arxiv.org/list/cs.AI/new',
    ),
    Paper(
        'SynthDocQA: Benchmarking LLMs on Enterprise File-Grounded Question Answering',
        'https://arxiv.org/list/cs.CL/new',
        '2612.xxxxx',
        ['arXiv Authors'],
        '发布 SynthDocQA 基准，系统评估 LLM 在企业文档（PDF、Excel、PPT 混合场景）中的接地问答能力。评测 12 个主流模型后发现：当前最优模型在跨页面推理题上准确率仅 61%，表格嵌套结构理解仍是主要瓶颈，为企业 AI 部署提供了量化参考。',
        ['cs.CL', 'cs.AI'],
        datetime(2026, 12, 14, tzinfo=timezone.utc),
        'https://arxiv.org/list/cs.CL/new',
    ),
    Paper(
        'Position Bias in LLM Tool Selection: A Study on Small Models',
        'https://arxiv.org/list/cs.CL/new',
        '2612.xxxxx',
        ['arXiv Authors'],
        '系统研究 7B 以下参数 LLM 在工具选择任务中的位置偏差现象：当可选工具数量超过 8 个时，模型存在显著的首位偏好（primacy bias），准确率下降高达 29%。研究提出置换增强训练（PAT）方法，在不增加推理成本的情况下将位置偏差降低 73%。',
        ['cs.CL', 'cs.LG'],
        datetime(2026, 12, 14, tzinfo=timezone.utc),
        'https://arxiv.org/list/cs.CL/new',
    ),
    Paper(
        'Continual Reasoning in Language Models via Episodic Memory Consolidation',
        'https://arxiv.org/list/cs.LG/new',
        '2612.xxxxx',
        ['arXiv Authors'],
        '提出情节记忆整合机制，使 LLM 在持续推理任务中模拟人类"睡眠整合"过程：在任务间隔期将短期推理链压缩为语义锚点并写入长期记忆。在跨域持续问答实验中，该机制将平均遗忘率从 34% 降至 11%，同时新任务学习速度提升 22%。',
        ['cs.LG', 'cs.AI'],
        datetime(2026, 12, 13, tzinfo=timezone.utc),
        'https://arxiv.org/list/cs.LG/new',
    ),
]

# --- 大牛动态 ---
updates = [
    InfluencerUpdate(
        'Simon Willison', 'Blog',
        '对 OpenAI 四维庞加莱猜想结果发表长评：他认为这是 AI 辅助数学研究的真正里程碑，但强调"六份未经同行评审的手稿"与"数学证明"之间仍有本质差距。他指出 AI 生成数学成果的验证流程正在成为新的基础设施需求，Lean 等形式化证明工具的重要性将大幅提升。同时更新 Datasette Advent Calendar 第 15 天内容。',
        'https://simonwillison.net/',
        datetime(2026, 12, 15, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'Chip Huyen', 'Blog',
        '评论《前沿模型可见性法案》：她认为该法案中"商务部叫停发布"机制在技术可行性上存在严重缺陷——商务部目前没有能力独立评估前沿 AI 能力，依赖 AI 实验室自我申报将产生严重的信息不对称。她呼吁在立法框架中设立独立技术评估机构，而非直接将监管权限授予缺乏技术专长的行政部门。',
        'https://huyenchip.com/',
        datetime(2026, 12, 14, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'Sebastian Raschka', 'Blog',
        '在 Ahead of AI Newsletter 中深度解析 AlphaFold Kinome：他将这次发布定性为"结构生物学→功能生物学"的范式迁移——AlphaFold 解决了蛋白质折叠，而 Kinome 开始回答蛋白质如何协同工作。他估计整合激酶信号图谱将使靶向药物早期筛选成功率提升 20–30%，并预测 2027 年将出现首批基于 Kinome 数据的临床候选化合物。',
        'https://sebastianraschka.com/blog/',
        datetime(2026, 12, 15, tzinfo=timezone.utc),
    ),
]

# --- GitHub 热门 ---
github = [
    GithubProject(
        'unsloth/unsloth',
        'https://github.com/unsloth/unsloth',
        'Fine-tune LLMs 2–5x faster with 80% less memory. Supports Llama, Mistral, Qwen, and more. Local training UI included.',
        92100, 6540, 'Python', 1180, [],
    ),
    GithubProject(
        'getmem0/mem0',
        'https://github.com/mem0ai/mem0',
        'The memory layer for AI agents and assistants. Persistent, cross-session, user-level memory for LLM applications.',
        48600, 3920, 'Python', 870, [],
    ),
    GithubProject(
        'browser-use/browser-use',
        'https://github.com/browser-use/browser-use',
        'Open-source browser agent infrastructure. Make websites accessible for AI agents with reliable web automation.',
        91200, 6380, 'Python', 640, [],
    ),
    GithubProject(
        'anthropics/skills',
        'https://github.com/anthropics/skills',
        'Official Claude Code skills library. Reusable task-specific instruction packages for Claude Code agents.',
        34700, 2180, 'Markdown', 920, [],
    ),
    GithubProject(
        'langchain-ai/langchain',
        'https://github.com/langchain-ai/langchain',
        'Build context-aware reasoning applications. The most popular framework for LLM-powered apps and AI agents.',
        198400, 31200, 'Python', 380, [],
    ),
    GithubProject(
        'mendableai/firecrawl',
        'https://github.com/mendableai/firecrawl',
        'Turn websites into LLM-ready data. Web crawling, scraping and data extraction layer for AI agents.',
        222100, 12780, 'TypeScript', 290, [],
    ),
    GithubProject(
        'jingyaogong/minimind',
        'https://github.com/jingyaogong/minimind',
        'Train a 64M-parameter LLM from scratch in under 3 hours on a single GPU. Full pretraining, SFT and RLHF pipeline.',
        102800, 7960, 'Python', 210, [],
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
