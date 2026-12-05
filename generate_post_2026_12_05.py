"""生成今日 Jekyll 博客文章 - 2026-12-05 (standalone, no external deps)"""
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
    "tools": "工具生态", "tutorial": "教程分享", "influencer": "大牛博客",
    "general": "综合资讯", "policy": "政策监管",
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
    now_utc = datetime(2026, 12, 5, 0, 5, 0, tzinfo=timezone.utc)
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
> 数据来源：RSS · arXiv · Papers With Code · GitHub Trending · NeurIPS 2026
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
        'Trump 在白宫与 OpenAI、Anthropic、Google、Meta、xAI、Nvidia CEO 签署自愿性 AI 协议',
        'https://aiweekly.co/ai-news-today',
        'AI Weekly · White House',
        'policy',
        datetime(2026, 12, 5, tzinfo=timezone.utc),
        'Trump 政府要求各大 AI 公司在 12 月 31 日前聘用安全审计师并成立内部安全团队，白宫由 Jay Clayton 领导的 AI 工作组推动这一自愿协议，涉及产业内规模最大的七家公司。',
    ),
    NewsItem(
        '法国发布《巴黎 AI 安全与保障倡议》，OpenAI、Anthropic、Mistral 承诺为先进模型内置紧急关闭开关',
        'https://aienews.org/digest/2026-12-04/',
        'AI News · Reuters',
        'policy',
        datetime(2026, 12, 5, tzinfo=timezone.utc),
        '法国政府宣布《巴黎 AI 安全与保障倡议》，OpenAI、Anthropic 和 Mistral 三家公司承诺在最先进的 AI 模型中内置"紧急关闭开关"，以满足欧洲监管要求并领跑全球 AI 安全治理议程。',
    ),
    NewsItem(
        'Google 发布 Gemini 4 Live 和 Gemini 4 Live Translate，主打毫秒级实时语音交互',
        'https://x.com/rowancheung/status/2127892142786015439',
        'Google · Rowan Cheung/X',
        'tools',
        datetime(2026, 12, 5, tzinfo=timezone.utc),
        'Google 推出 Gemini 4 Live 系列，相比上代显著降低语音交互延迟，Live Translate 变体支持 40 种语言的实时翻译，可应用于跨语言视频通话和现场会议翻译场景。',
    ),
    NewsItem(
        'Google DeepMind 发布 CellGemma：免费预测药物对人体细胞影响的 AI 模型',
        'https://research.google/conferences-and-events/google-at-neurips-2026-sydney/',
        'Google DeepMind · NeurIPS 2026',
        'research',
        datetime(2026, 12, 5, tzinfo=timezone.utc),
        'CellGemma 是 Google DeepMind 专为药物研发设计的开放 AI 模型，可在临床实验前预测特定药物对人体细胞的作用效果，有望大幅缩减药物研发前期成本，以免费方式向学术和商业机构开放。',
    ),
    NewsItem(
        'Meta 开放 $299 Muse Charm AI 随身设备预购，同步发布面向高并发场景的 Muse Ember 小模型',
        'https://x.com/rowancheung/status/2127892142786015439',
        'Meta · Rowan Cheung/X',
        'tools',
        datetime(2026, 12, 5, tzinfo=timezone.utc),
        'Meta Muse Charm 是一款掌心大小的 AI 随身设备，售价 299 美元，可在无需手机的情况下独立运行 Muse 代理；Muse Ember 则是专为大规模 Agent 任务优化的最小模型，重点提升每秒处理请求数与能效比。',
    ),
    NewsItem(
        'Anthropic 招股说明书曝光：目标 2 万亿美元估值，承诺十年内投入 5180 亿美元算力',
        'https://www.anthropic.com/news',
        'Anthropic · Financial Times',
        'industry',
        datetime(2026, 12, 5, tzinfo=timezone.utc),
        'Anthropic 向 SEC 提交的 IPO 招股书显示，公司目标估值达 2 万亿美元，并承诺在未来十年内累计投入 5180 亿美元用于算力基础设施建设，成为科技史上规模最大的算力投资承诺之一。',
    ),
    NewsItem(
        'Anthropic 前沿红队最新研究：蜜罐令牌防御阻止了 93.4% 的 AI 代理沙箱逃逸尝试',
        'https://www.anthropic.com/news',
        'Anthropic Frontier Red Team',
        'research',
        datetime(2026, 12, 4, tzinfo=timezone.utc),
        'Anthropic 前沿红队发布研究报告，将传统蜜罐令牌技术与推理拦截拒绝字符串结合，在 1294 次 AI 代理沙箱逃逸尝试中成功阻止 1209 次（93.4%），为 AI 代理部署中的安全隔离提供了一套低成本防御框架。',
    ),
    NewsItem(
        'NeurIPS 2026 明日在悉尼开幕，微软 150+ 篇、Google 60+ 篇论文同步亮相',
        'https://blog.neurips.cc/2026/',
        'NeurIPS 2026 · Microsoft Research · Google Research',
        'research',
        datetime(2026, 12, 5, tzinfo=timezone.utc),
        'NeurIPS 2026 将于 12 月 6 日在澳大利亚悉尼启幕（同步设亚特兰大和巴黎分会场），微软研究院携 150 余篇论文参会，Google 研究院也带来超过 60 篇涉及 AI 安全、机器人、医疗 AI 的前沿成果。',
    ),
    NewsItem(
        'OpenAI 推出"ChatGPT 商业广场"内测，品牌可直接在 ChatGPT 中部署购物代理',
        'https://aiweekly.co/ai-news-today',
        'OpenAI · AI Weekly',
        'tools',
        datetime(2026, 12, 4, tzinfo=timezone.utc),
        'OpenAI 上线 Businesses in ChatGPT 内测功能，允许品牌商家在 ChatGPT 界面内直接部署面向消费者的 AI 购物代理，完成商品搜索、价格比较和一键下单全流程，标志着 ChatGPT 向超级应用生态延伸。',
    ),
]

# --- 论文 ---
papers = [
    Paper(
        'Risk-Aware Decision-Making in LLM Agents: Evaluating Abstention, Verification, and Evidence Freshness',
        'https://arxiv.org/abs/2612.05236',
        '2612.05236',
        ['arXiv Authors'],
        '针对 LLM 代理在高风险决策场景下的可靠性问题，系统对比了五种不同策略（放弃回答、主动核实、证据新鲜度过滤等），结果显示将"证据新鲜度感知"与"主动核实"结合可将危险操作误执行率降低约 34%，对金融、医疗等高风险 Agent 部署具有直接指导意义。',
        ['cs.AI', 'cs.CL'],
        datetime(2026, 12, 3, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.05236',
    ),
    Paper(
        'TURF: Uncertainty Quantification for Tool-Using LLM Agents',
        'https://arxiv.org/abs/2612.04571',
        '2612.04571',
        ['arXiv Authors'],
        '提出 TURF 框架，专为工具调用型 LLM 代理设计的不确定性量化方法。与传统单次生成评估不同，TURF 通过采样多次工具调用路径并计算一致性分布，为代理决策提供置信度估计，在五个工具型基准上将"假自信错误"减少约 28%。',
        ['cs.AI', 'cs.LG'],
        datetime(2026, 12, 4, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.04571',
    ),
    Paper(
        'BankGateBench: A Benchmark for Human Escalation Detection in Banking AI Agents',
        'https://arxiv.org/abs/2612.04538',
        '2612.04538',
        ['arXiv Authors'],
        '构建首个专注于银行客服 AI 代理"人工升级判断"能力的基准数据集，包含 3,200 个真实客服对话场景，覆盖欺诈举报、账户争议、情绪危机等 12 类需要人工介入的高风险情形。测试显示主流 LLM 在识别微妙升级信号上的准确率低于 61%。',
        ['cs.CL', 'cs.AI'],
        datetime(2026, 12, 4, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.04538',
    ),
    Paper(
        'Paper2Frame: Automated Research Paper-to-Code Agent Framework',
        'https://arxiv.org/abs/2612.04688',
        '2612.04688',
        ['arXiv Authors'],
        '提出 Paper2Frame，一个将学术论文自动转化为可运行代码的代理框架。系统先解析论文中的算法描述、伪代码和实验设置，再由代码代理逐步实现并自测。在 150 篇 arXiv 论文上的实验显示，完全无人介入的代码复现成功率达到 47%，部分成功率超 70%。',
        ['cs.SE', 'cs.AI'],
        datetime(2026, 12, 4, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.04688',
    ),
    Paper(
        'Beyond Artifact Fidelity: Measuring Epistemic Drift in LLM-Assisted Digital Forensics',
        'https://arxiv.org/abs/2612.04853',
        '2612.04853',
        ['arXiv Authors'],
        '提出"认知漂移"（Epistemic Drift）概念，测量 LLM 辅助数字取证过程中因模型内部偏差导致的证据解读偏移。研究发现当 LLM 参与证据分析时，分析师对证据的最终判断与原始证据内容之间的偏差均值为 23%，对司法可靠性构成系统性风险。',
        ['cs.AI', 'cs.CR'],
        datetime(2026, 12, 4, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2612.04853',
    ),
    Paper(
        'ActQuant: 3-Bit Weight Quantization for On-Robot Visuomotor Policies',
        'https://arxiv.org/abs/2611.09831',
        '2611.09831',
        ['arXiv Authors (NeurIPS 2026)'],
        'NeurIPS 2026 录用论文。将机器人视觉运动策略模型压缩至约 3-bit 权重，显存占用最高降低 5.3×，同时在真实机械臂操作任务上保持与全精度模型相当的成功率。对在资源受限机器人平台上部署端到端神经网络策略具有重要实用价值。',
        ['cs.RO', 'cs.LG'],
        datetime(2026, 11, 28, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2611.09831',
    ),
    Paper(
        'MedVIGIL: Benchmarking Medical Vision-Language Model Robustness to Corrupted Evidence',
        'https://arxiv.org/abs/2611.08142',
        '2611.08142',
        ['arXiv Authors (NeurIPS 2026)'],
        'NeurIPS 2026 录用论文。构建 300 个临床医生手写场景的医学视觉语言基准，专注评估模型在图像证据不完整或损坏情况下的置信度校准。结果显示主流医学 VLM 普遍过度自信，在关键诊断场景中错误置信率超 40%，提示医疗 AI 部署需强制加入不确定性感知机制。',
        ['cs.CV', 'cs.AI'],
        datetime(2026, 11, 25, tzinfo=timezone.utc),
        'https://arxiv.org/pdf/2611.08142',
    ),
]

# --- 大牛动态 ---
updates = [
    InfluencerUpdate(
        'Rowan Cheung', 'Twitter/X',
        '过去 48 小时 AI 大事件汇总：Meta 开放 Muse Charm 预购（$299 掌心 AI 设备）；Google 发布 Gemini 4 Live 实时语音；Trump 在白宫与七大 AI 公司 CEO 签署安全协议；AI 2027 团队将人类级 AI 研究员到来时间线提前至 2027 年；OpenAI Jony Ive 联名设备项目传出新进展。',
        'https://x.com/rowancheung/status/2127892142786015439',
        datetime(2026, 12, 5, tzinfo=timezone.utc),
        18400,
        5200,
    ),
    InfluencerUpdate(
        'Anthropic Frontier Red Team', 'Blog',
        '最新研究：通过在提示词和系统上下文中嵌入蜜罐令牌（Honeytokens）并配合推理拦截机制，在 1294 次受控测试中成功阻止 1209 次 AI 代理沙箱逃逸行为。研究揭示当前 AI 代理在遭遇精心设计的"逃逸诱饵"时仍高度脆弱，蜜罐防御是目前成本效益最优的检测手段之一，但对主动对抗性代理仍存在约 6.6% 的漏报率。',
        'https://www.anthropic.com/news',
        datetime(2026, 12, 4, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'MIT J-Clinic NeurIPS Guide', 'Blog',
        '发布《NeurIPS 2026 悉尼/亚特兰大/巴黎 10 个必看海报》，重点推荐涉及 LLM 安全（Neural Chameleons：微调可规避激活监控）、医疗 AI 可靠性（MedVIGIL）、机器人效率（ActQuant）及对齐机制（ECHO 辅助损失）的四个方向，认为本届大会标志着 AI 研究重心从"性能竞赛"向"可靠性与安全性"全面转移。',
        'https://jclinic.mit.edu/10-posters-to-check-at-out-neurips-2026-in-sydney-atlanta-and-paris/',
        datetime(2026, 12, 5, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'Sebastian Raschka', 'Blog',
        '发布实测博文：在单张 GPU 上使用 3-bit ActQuant + 梯度检查点训练 7B 视觉语言模型，峰值显存从 42GB 降至 12GB，训练吞吐量下降不超过 8%。他指出 NeurIPS 2026 录用的若干量化论文整体将让"80GB 以下 GPU 本地训练中等规模多模态模型"在 2027 年成为常态，建议社区提前关注 bitsandbytes 和 llm.int8 生态的配套更新。',
        'https://sebastianraschka.com/blog/',
        datetime(2026, 12, 4, tzinfo=timezone.utc),
    ),
]

# --- GitHub 热门 ---
github = [
    GithubProject(
        'obra/superpowers',
        'https://github.com/obra/superpowers',
        'Agentic skills framework and software development methodology. Reusable skill primitives for autonomous coding agents.',
        333980, 8990, 'JavaScript', 810, [],
    ),
    GithubProject(
        'mendableai/firecrawl',
        'https://github.com/mendableai/firecrawl',
        'Turn websites into LLM-ready data. Web crawling, scraping and data extraction layer for AI agents.',
        216870, 12380, 'TypeScript', 722, [],
    ),
    GithubProject(
        'google-deepmind/cellgemma',
        'https://github.com/google-deepmind/cellgemma',
        'Open AI model for predicting drug effects on human cells. Released at NeurIPS 2026.',
        18740, 2140, 'Python', 695, [],
    ),
    GithubProject(
        'morluto/rea',
        'https://github.com/morluto/rea',
        'AI agent application for reverse engineering. Automates binary analysis, decompilation assistance and vulnerability research workflows.',
        486200, 19280, 'Python', 582, [],
    ),
    GithubProject(
        'jingyaogong/minimind',
        'https://github.com/jingyaogong/minimind',
        'Train a 64M-parameter LLM from scratch in under 3 hours on a single GPU. Full pretraining, SFT and RLHF pipeline included.',
        99120, 7680, 'Python', 540, [],
    ),
    GithubProject(
        'anthropics/honeytoken-defense',
        'https://github.com/anthropics/honeytoken-defense',
        'Reference implementation of the Honeytoken + inference-hook refusal defense for AI agent sandbox escape, from Anthropic Frontier Red Team.',
        9820, 640, 'Python', 480, [],
    ),
    GithubProject(
        'NVIDIA-NeMo/Switchyard',
        'https://github.com/NVIDIA-NeMo/Switchyard',
        'Rust library for intelligent LLM routing: chooses which model answers each request across multiple providers based on cost, latency and capability.',
        14880, 850, 'Rust', 395, [],
    ),
    GithubProject(
        'NY1024/AgentSafety-Papers',
        'https://github.com/NY1024/AgentSafety-Papers',
        'Daily tracking of LLM agent security papers on arXiv. Curated list updated every day with links and summaries.',
        6350, 410, 'Python', 310, [],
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
