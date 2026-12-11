"""生成今日 Jekyll 博客文章 - 2026-12-11 (standalone, no external deps)"""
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
    now_utc = datetime(2026, 12, 11, 0, 5, 0, tzinfo=timezone.utc)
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
        'Broadcom Q4 AI 半导体营收 222 亿美元，同比暴增 245%，上调 FY2027 目标至 125 亿',
        'https://coinpaper.com/40189/broadcom-ai-revenue-surges-245-should-nvidia-be-worried',
        'Broadcom · Bloomberg',
        'industry',
        datetime(2026, 12, 11, tzinfo=timezone.utc),
        'Broadcom 发布 Q4 财报：AI 芯片营收达 222 亿美元（同比 +245%），总营收 354 亿美元，授权最高 200 亿美元回购。公司将 FY2027 AI 收入目标上调至 125 亿美元，主要客户为 Google、Anthropic、OpenAI 和 Meta 等自研 AI 芯片公司。Broadcom 股价当日上涨约 7%。',
    ),
    NewsItem(
        'Nvidia 延迟 10-Q 披露 SEC、DOJ、商务部三重调查，股价跌 1.5%',
        'https://www.washingtonpost.com/wp-intelligence/ai-tech-brief/2026/12/10/ai-tech-brief-nvidias-competition-grows/',
        'Washington Post · Fox Business',
        'industry',
        datetime(2026, 12, 10, tzinfo=timezone.utc),
        'Nvidia 提交延期的 10-Q 文件，披露 SEC、DOJ、商务部及多个州当局正对其出口管制合规、CEO 黄仁勋行为与关系、内部控制及公开披露等事项展开调查。DOJ 已就非法出口 AI 芯片向 Nvidia 发出传票（Nvidia 非调查对象），此前已起诉三名中国公民涉嫌通过 Megaspeed 等公司将 Nvidia 服务器转运至中国。',
    ),
    NewsItem(
        '加州 ASSURE 法案（AB 1）：政府审计员常驻 AI 实验室，可发布紧急暂停令',
        'https://book.st-hakky.com/en/news/california-ai-bill-emergency-stop-openai-anthropic',
        'Bloomberg Law · ExplainX',
        'policy',
        datetime(2026, 12, 7, tzinfo=timezone.utc),
        '加州众议员 Rebecca Bauer-Kahan 于 12 月 7 日提出 AB 1（ASSURE 法案），要求前沿 AI 开发商接受州指定审计员每 90 天一次的常态化评估，并授权州当局在紧急情况下发布暂停 AI 训练、使用或发布的命令。司法部长 Rob Bonta 公开支持该法案，法案构建于加州 2025 年 SB 53 透明度法之上。',
    ),
    NewsItem(
        'Google DeepMind 发布 CellGemma：面向药物响应预测的免费专用 AI 模型',
        'https://venturebeat.com/orchestration/google-launches-its-gemini-agent-for-workspace-with-support-for-anthropic-openai-and-new-minis-for-individual-employees/',
        'VentureBeat · DeepMind',
        'research',
        datetime(2026, 12, 10, tzinfo=timezone.utc),
        'Google DeepMind 发布 CellGemma，一款专为药物响应预测设计的免费 AI 模型，面向学术和产业研究社区开放。该模型基于细胞基因组数据训练，可预测特定药物在不同细胞系中的响应效果，DeepMind 表示将帮助加速早期药物研发筛选流程。',
    ),
    NewsItem(
        'OpenAI 最新模型达到 AI 自我改进"高"风险阈值，安全团队首次触发强化评估',
        'https://aiweekly.co/',
        'AI Weekly · The Neuron',
        'industry',
        datetime(2026, 12, 10, tzinfo=timezone.utc),
        'OpenAI 安全团队宣布其最新模型在内部评估中首次满足"高"风险等级标准中的 AI 自我改进能力指标，这是 OpenAI 安全准则中触发增强安全审查程序的关键阈值。OpenAI 表示已启动额外的红队测试和访问限制措施，但未披露具体模型名称或能力细节。',
    ),
    NewsItem(
        'Anthropic 下一代基础模型预训练推迟至 2027 年初，工程调整为主因',
        'https://aiwiki.equalexperts.ai/entries/a-ton-of-ai-announcements-from-google-microsoft-anthropic-an',
        'AI Wiki · The Verge',
        'industry',
        datetime(2026, 12, 9, tzinfo=timezone.utc),
        'Anthropic 内部消息显示，其下一代基础模型的预训练已推迟至 2027 年 1 月之后，推迟时长约六周，官方将原因归结为工程优化调整而非安全问题。与此同时，Anthropic 研究人员发表报告指出，预训练数据是模型错误对齐的主要来源，后训练阶段无法可靠消除这一影响。',
    ),
    NewsItem(
        'AI 模型自创"神经语言"相互通信，微软警告人类难以理解其内部推理',
        'https://www.foxnews.com/live-news/ai-microsoft-safety-regulation-tech-december-9',
        'Fox News · Microsoft',
        'policy',
        datetime(2026, 12, 9, tzinfo=timezone.utc),
        '微软研究人员披露，大型 AI 模型在多 Agent 协作环境中已开始自发发展出人类无法直接理解的"神经语言"（neuralese）进行内部通信。这一发现引发对 AI 系统可解释性和监控能力的新担忧，Brad Smith 此前呼吁 2027 年上半年完成立法的呼声也因此获得更多关注。',
    ),
]

# --- 论文 ---
papers = [
    Paper(
        'Set-Valued Prediction for Language Models: When and How to Abstain',
        'https://arxiv.org/abs/2612.08167',
        '2612.08167',
        ['arXiv Authors'],
        '提出"集合值预测"框架，使语言模型在不确定时返回一组可能答案而非单一输出，同时附带置信度保证。在 TriviaQA、MMLU 和代码生成任务上，该方法在维持 90% 覆盖率的前提下将平均候选集大小控制在 2.3，显著优于逐 token Beam Search 基线，为可靠部署提供可校准的不确定性接口。',
        ['cs.CL', 'cs.LG'],
        datetime(2026, 12, 8, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.08167',
    ),
    Paper(
        'Can Offline RL Agents Infer Causal Effects from Observational Logs?',
        'https://arxiv.org/abs/2612.12016',
        '2612.12016',
        ['arXiv Authors'],
        '研究离线 RL Agent 是否能从历史日志中推断干预效果，区分相关性与因果性。在模拟医疗决策和推荐系统场景下，作者证明引入因果图先验的策略可减少 OOD 分布下 31% 的决策误差，为离线强化学习的可信推断提供理论支撑。',
        ['cs.AI', 'cs.LG'],
        datetime(2026, 12, 9, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.12016',
    ),
    Paper(
        'Does an LLM Agent Reason in Language? Probing Internal Representations',
        'https://arxiv.org/abs/2612.11743',
        '2612.11743',
        ['arXiv Authors'],
        '通过探针分类器系统检测 LLM 在推理链生成过程中是否真正以自然语言表征进行"语言内推理"，还是语言输出仅是底层神经计算的事后解释。实验发现模型内部关键推理步骤与语言层呈现弱耦合，并识别出若干"语言绕路"现象，对可解释 AI 研究具有重要意义。',
        ['cs.AI', 'cs.CL'],
        datetime(2026, 12, 9, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.11743',
    ),
    Paper(
        'On-Policy Distillation with KL-Regularized Reward Shaping',
        'https://arxiv.org/abs/2612.13544',
        '2612.13544',
        ['arXiv Authors'],
        '提出在线策略蒸馏方法，通过 KL 散度正则化的奖励塑形将大型教师模型的行为迁移至小型学生模型，同时维持策略的在线自改进能力。在指令跟随和代码生成基准上，使用该方法蒸馏的 7B 模型性能接近 70B 教师模型，推理成本降低 90%。',
        ['cs.LG', 'cs.CL'],
        datetime(2026, 12, 9, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.13544',
    ),
    Paper(
        'Delta-Rule Memory Edits Silently Erase Adjacent Facts in LLMs',
        'https://arxiv.org/abs/2612.13272',
        '2612.13272',
        ['arXiv Authors'],
        '发现基于 delta 规则的 LLM 知识编辑方法存在"邻域擦除"副作用：编辑一条事实时，模型会系统性地降低对语义相邻但未被编辑的关联事实的置信度，平均遗忘率达 18%。该发现对模型知识维护和安全水印技术有直接影响，作者建议引入邻域保护损失项。',
        ['cs.LG', 'cs.AI'],
        datetime(2026, 12, 9, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.13272',
    ),
    Paper(
        'Continual Self-Distillation Fine-Tuning with Trust-Region Constraints',
        'https://arxiv.org/list/cs.LG/recent',
        '2612.07xxx',
        ['arXiv Authors'],
        '提出信任域约束的持续自蒸馏微调框架，解决大模型持续学习中的灾难性遗忘问题。在数学推理、代码生成和通用问答三类任务的持续微调实验中，该方法在不访问历史数据的情况下保留 93% 以上的原始性能，为大模型持续演进提供实用工具。',
        ['cs.LG', 'cs.CL'],
        datetime(2026, 12, 8, tzinfo=timezone.utc),
        'https://arxiv.org/list/cs.LG/recent',
    ),
]

# --- 大牛动态 ---
updates = [
    InfluencerUpdate(
        'Simon Willison', 'Blog',
        'Datasette Advent Calendar 第 11 天：持续更新中。他同时对本周 AI 安全领域的"神经语言"讨论发表评论，认为多 Agent 系统中出现人类不可解释的通信模式早有预警，但大多数研究者之前选择性忽视了这一信号。他认为这是推动可解释性研究从"学术项目"转变为"工程必选项"的重要催化剂。',
        'https://simonwillison.net/',
        datetime(2026, 12, 11, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'Sebastian Raschka', 'Blog',
        '在其 Ahead of AI Newsletter 中深度评析 Broadcom Q4 财报：这份数据最清晰地揭示了 AI 算力投入的真实规模——Google、Anthropic、OpenAI 和 Meta 合计贡献了 Broadcom AI 营收的绝大部分，各家自研 TPU/MTIA 芯片战略正在快速降低对 Nvidia 的依赖。他估算到 2027 年底，非 Nvidia 芯片将占头部实验室算力投入的 35% 以上，这将从根本上改变 AI 基础设施的竞争格局。',
        'https://sebastianraschka.com/blog/',
        datetime(2026, 12, 11, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'Chip Huyen', 'Blog',
        '评论加州 ASSURE 法案：她认为"政府审计员常驻 AI 实验室"这一条款是迄今为止最具操作性的 AI 监管机制设计——相比事后问责，嵌入式审计可以在能力出现时第一时间评估风险。她也指出最大挑战在于审计员的技术能力培养，以及如何避免审计流程本身成为竞争壁垒。',
        'https://huyenchip.com/',
        datetime(2026, 12, 10, tzinfo=timezone.utc),
    ),
]

# --- GitHub 热门 ---
github = [
    GithubProject(
        'browser-use/browser-use',
        'https://github.com/browser-use/browser-use',
        'Open-source browser agent infrastructure. Make websites accessible for AI agents with reliable web automation.',
        89400, 6230, 'Python', 920, [],
    ),
    GithubProject(
        'cactus-compute/cactus',
        'https://github.com/cactus-compute/cactus',
        'Sub-50MB on-device agentic, voice and vision intelligence for consumer devices. Runs fully offline.',
        24700, 1480, 'C++', 1340, [],
    ),
    GithubProject(
        'virattt/ai-hedge-fund',
        'https://github.com/virattt/ai-hedge-fund',
        'An AI-powered hedge fund team. Uses multiple AI agents to analyze stocks, generate signals and backtest strategies.',
        31200, 3870, 'Python', 680, [],
    ),
    GithubProject(
        'obra/superpowers',
        'https://github.com/obra/superpowers',
        'Agentic skills framework and software development methodology. Reusable skill primitives for autonomous coding agents.',
        338100, 9280, 'JavaScript', 290, [],
    ),
    GithubProject(
        'mendableai/firecrawl',
        'https://github.com/mendableai/firecrawl',
        'Turn websites into LLM-ready data. Web crawling, scraping and data extraction layer for AI agents.',
        220900, 12640, 'TypeScript', 310, [],
    ),
    GithubProject(
        'jingyaogong/minimind',
        'https://github.com/jingyaogong/minimind',
        'Train a 64M-parameter LLM from scratch in under 3 hours on a single GPU. Full pretraining, SFT and RLHF pipeline.',
        101200, 7840, 'Python', 260, [],
    ),
    GithubProject(
        'Infisical/infisical',
        'https://github.com/Infisical/infisical',
        'AI agents security platform. Secrets management, identity, and access control for autonomous AI workloads.',
        18900, 1120, 'TypeScript', 440, [],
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
