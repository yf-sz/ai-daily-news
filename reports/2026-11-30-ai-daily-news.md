---
layout: post
title: "AI 日报 · 2026年11月30日"
date: 2026-11-30 00:03:46 +0000
categories:
  - "AI日报"
tags:
  - "AI"
  - "AI日报"
  - "LG"
  - "人工智能"
  - "每日新闻"
description: "今日 AI 速报：6 条资讯 · 5 篇论文 · 5 个热门项目"
toc: true
---

> **今日 AI 速报：6 条资讯 · 5 篇论文 · 5 个热门项目**
> 数据来源：RSS · arXiv · Papers With Code · GitHub Trending
> 生成时间：2026-11-30 00:03 UTC

---

## 📰 今日 AI 资讯


### 🔬 研究前沿

- **[DeepSeek Math-V2：首个 Apache 2.0 开源 IMO 金牌级数学大模型](https://aiweekly.co/alerts/deepseek-ships-math-v2-first-open-weight-imo-gold-model)**  
  `AI Weekly / DeepSeek` · 11-27 00:00 UTC
  DeepSeek 发布 685B 参数开源数学大模型 DeepSeekMath-V2，以 Apache 2.0 协议开放权重，成为首个在 IMO 达到金牌水平的开源模型。该模型在 IMO 2025 中解出 6 题中的 5 题，Putnam 2024 得分 118/120。权重已发布于 GitHub 和 Hugging …


### 🏭 产业动态

- **[Google 寻求更多 SpaceX 算力，$920M/月 GPU 租赁协议再升级](https://finance.yahoo.com/sectors/technology/articles/google-pay-spacex-920-million-211544760.html)**  
  `Yahoo Finance / The Next Web` · 11-28 00:00 UTC
  Elon Musk 在 X 上表示 Google 希望在现有协议外追加租赁更多 SpaceX 算力。此前 Google 已与 SpaceX 签订每月 9.2 亿美元、约 11 万张 Nvidia GPU 的租赁协议，合同总价值约 300 亿美元，预计执行至 2029 年 6 月。Musk 同时指出，大规模 GPU 块的…

- **[CBS 调查：Nvidia 向两家中资加州企业出售顶级 AI 芯片](https://techcrunch.com/category/artificial-intelligence/)**  
  `CBS / TechCrunch` · 11-29 00:00 UTC
  CBS 新闻调查称，Nvidia 已向两家在加州注册但具有中国背景的公司出售高端 AI 芯片。白宫经济顾问随即表示，若查实中国获取相关芯片，必须进一步收紧出口管制。事件引发对现行出口限制执法漏洞的广泛关注。

- **[Claude.ai 隐私设置页删除训练数据退出开关，引发用户隐私争议](https://emergent.sh/news/claude-ai-removes-training-opt-out-sparking)**  
  `Emergent.sh / Hacker News` · 11-28 00:00 UTC
  多名用户报告称 Claude.ai 网页端的隐私设置中，用于拒绝训练数据使用的 toggle 已消失，相关讨论首先在 Hacker News 上发酵。部分分析认为，Team 和 Enterprise 计划默认关闭训练，可能导致部分账户不再显示该开关，但 Anthropic 尚未发布官方声明。

- **[Trump 称 SEC 将强制使用"超级智能"术语，AI 语义争议引热议](https://business-standard.com/amp/world-news/sec-plans-to-mandate-use-of-super-intelligence-term-for-ai-says-trump-126112900115_1.html)**  
  `Business Standard` · 11-29 00:00 UTC
  Trump 在公开发言中声称，SEC 将很快要求监管文件中使用"超级智能"（super intelligence）而非"AI"来描述相关技术。法律专家指出，这类监管语义要求需要经历正式规则制定程序，目前尚无具体立法或监管文本支持该主张。


### 🛠️ 工具生态

- **[Meta 将 Muse AI 助手接入 Instagram DM，实现消息内 AI 对话](https://techcrunch.com/category/artificial-intelligence/)**  
  `TechCrunch` · 11-28 00:00 UTC
  Meta 宣布将其 Muse AI 助手整合至 Instagram 私信（DM）功能中，用户可在消息线程内直接与 Muse 对话，获得创作建议、内容摘要等能力。此举是 Meta 推进全平台 AI 嵌入战略的最新举措，继 WhatsApp 和 Messenger 之后扩展到 Instagram。


---

## 📄 最新论文速览

**1. [META-IR: Meta-Introspective Reasoning for Adaptive Safety Alignment in LLM](https://arxiv.org/abs/2611.10089)**
  👤 arXiv Authors &nbsp;|&nbsp; 📂 `cs.AI · cs.CL` &nbsp;|&nbsp; 🗓 2026-11-06

  > 提出元内省推理（META-IR）框架，使 LLM 在推理时自适应调整安全对齐策略。在 Llama-3.1-8B-Instruct 和 Qwen-2-7B-Instruct 上验证，改善了对齐适应速度与鲁棒性，已被 ICME 2026 接收。

**2. [Evaluation and Restoration of Safety in Reasoning-Tuned LLMs](https://arxiv.org/abs/2611.33515)**
  👤 arXiv Authors &nbsp;|&nbsp; 📂 `cs.AI · cs.LG` &nbsp;|&nbsp; 🗓 2026-11-24

  > 研究推理微调对 LLM 安全性的影响，发现推理能力提升未必带来安全性同步改善。提出 ESPG 方法，结合进化策略与后训练防护措施，可在保留推理能力的同时恢复安全水平，提供了评测推理安全的新指标。

**3. [RECLAIM: Can Agents Reproduce the Claims of Machine Learning Papers?](https://arxiv.org/pdf/2609.28850)**
  👤 arXiv Authors &nbsp;|&nbsp; 📂 `cs.LG · cs.AI` &nbsp;|&nbsp; 🗓 2026-09-29

  > 构建基准测试 RECLAIM，评估 AI 代理能否自动复现机器学习论文中的核心实验声明。研究发现主流 LLM 代理在无辅助情况下仅能复现约 30% 的声明，主要瓶颈在于代码执行环境配置和超参数理解。为 AI 辅助科学可复现性研究提供了系统评估框架。

**4. [ReproBridge: Building Reproducibility into ML Research Artifacts](https://arxiv.org/pdf/2611.08452)**
  👤 arXiv Authors &nbsp;|&nbsp; 📂 `cs.LG · cs.SE` &nbsp;|&nbsp; 🗓 2026-11-11

  > 提出 ReproBridge，一套将可复现性需求嵌入机器学习研究制品的工程工具集，支持自动生成环境快照、实验记录和参数索引。与 RECLAIM 形成互补，从制品侧降低复现门槛。适用于 arXiv 投稿与代码仓库同步发布场景。

**5. [Auditing AI Peer Reviewers: A Benchmark on Real Scientific Papers](https://arxiv.org/pdf/2611.17052)**
  👤 arXiv Authors &nbsp;|&nbsp; 📂 `cs.AI · cs.DL` &nbsp;|&nbsp; 🗓 2026-11-20

  > 构建基于真实论文的 AI 同行评审审计基准，对比多款 LLM 评审意见与人类专家评审的一致性。发现 LLM 在技术细节错误检测上表现弱于人类，但在形式规范性评估上相当。研究揭示了 LLM 被滥用于评审的潜在风险，为学术诚信政策提供实证依据。


---

## 🧑‍🔬 大牛动态


### Blog

**[Simon Willison](https://simonwillison.net/)** · 11-29 00:00 UTC

在个人博客撰文梳理 DeepSeekMath-V2 的开源意义：这是首个以 Apache 2.0 协议发布的 IMO 金牌级数学模型，权重开放让学术界可自由研究其推理结构。Willison 同时关注到 Anthropic 训练退出 toggle 消失事件，认为这种隐性策略变更正在成为 AI 公司的普遍操作，呼吁行业提升透明度。


**[Gary Marcus](https://garymarcus.substack.com/)** · 11-29 00:00 UTC

发布评论文章分析 DeepSeekMath-V2 的 IMO 金牌成绩：认为数学竞赛成绩不能直接外推至通用推理能力，并指出模型在形式化证明以外的开放数学问题上仍存在显著局限。同时对 AI 同行评审被滥用的问题发表警示，认为学术界亟需制定明确使用政策。



### Twitter/X

**[Elon Musk](https://x.com/i/trending/2126589843874648450)** · 11-28 00:00 UTC

在 X 上表示 Google 希望在现有 $920M/月协议外购买更多 SpaceX GPU 算力，并透露大规模 GPU 块的租金仍在涨价，但 5000 张以下小规模租赁价格正在下降。同时对中国背景企业购买 Nvidia 高端 AI 芯片一事评论，称出口管制执行需要更严格的所有权穿透审查。

❤️ 48,200 · 🔁 9,100


---

## 🔥 GitHub 热门 AI 项目

**1. [stablyai/orca](https://github.com/stablyai/orca)**
  ⭐ 117,900 &nbsp;·&nbsp; 🍴 7,500 &nbsp;·&nbsp; `Python` · 今日 **+1100** ⭐
  Multi-coding-agent orchestration tool supporting Claude Code, Codex and Cursor agents in parallel. Surged 1,100+ stars t…

**2. [baarai/artex](https://github.com/baarai/artex)**
  ⭐ 38,200 &nbsp;·&nbsp; 🍴 4,100 &nbsp;·&nbsp; `Python` · 今日 **+420** ⭐
  Autonomous AI penetration testing system. Triages vulnerabilities, generates exploits, and reports findings. Gained 11,5…

**3. [patchy631/ai-engineering-hub](https://github.com/patchy631/ai-engineering-hub)**
  ⭐ 40,466 &nbsp;·&nbsp; 🍴 5,200 &nbsp;·&nbsp; `Jupyter Notebook` · 今日 **+95** ⭐
  93+ hands-on AI engineering tutorials covering RAG, agents, multimodal pipelines and production deployment. One of the f…

**4. [NY1024/AgentSafety-Papers](https://github.com/NY1024/AgentSafety-Papers)**
  ⭐ 6,800 &nbsp;·&nbsp; 🍴 420 &nbsp;·&nbsp; `Python` · 今日 **+85** ⭐
  Daily auto-updated tracker of LLM agent security and safety papers on arXiv. Fast becoming the go-to reference for resea…

**5. [elementalsouls/Claude-BugHunter](https://github.com/elementalsouls/Claude-BugHunter)**
  ⭐ 20,800 &nbsp;·&nbsp; 🍴 1,900 &nbsp;·&nbsp; `TypeScript` · 今日 **+290** ⭐
  Automated bug hunting skill for Claude Code. Runs static analysis, fuzzing and AI-powered code review in one workflow. #…


---

*本文由 [AI Daily News](https://github.com/yf-sz/ai-daily-news) 自动收集生成，每日定时发布。*
