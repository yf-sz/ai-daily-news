"""生成今日 Jekyll 博客文章 - 2026-11-29"""
import sys
sys.path.insert(0, '/home/user/ai-daily-news')

from src.blog_publisher import generate_jekyll_post
from src.collectors.news_collector import NewsItem
from src.collectors.paper_collector import Paper
from src.collectors.influencer_collector import InfluencerUpdate, GithubProject
from datetime import datetime, timezone

# --- 资讯 ---
news = [
    NewsItem(
        'Anthropic 将 MCP Tasks 与 MCP Elicitation 升级为正式可用',
        'https://sharedsapience.substack.com/p/the-century-report-november-28-2026',
        'The Century Report',
        'tools',
        datetime(2026, 11, 28, tzinfo=timezone.utc),
        'Anthropic 宣布 MCP Tasks 和 MCP Elicitation 两项功能正式转为 GA，向 Pro、Max、Ultra 计划全面开放，Team 和 Enterprise 计划正在分批推送。这是 MCP 生态自年初以来最大规模的一次能力发布，标志着结构化任务调度与交互式请求确认成为平台标准特性。',
    ),
    NewsItem(
        'Anthropic 开放 Claude Duet 研究预览版：首站印度',
        'https://sharedsapience.substack.com/p/the-century-report-november-28-2026',
        'The Century Report / Anthropic',
        'tools',
        datetime(2026, 11, 28, tzinfo=timezone.utc),
        'Anthropic 将 Claude Duet 研究预览推进至印度市场，不同计划用户可通过等待名单、公开 Beta 或私人 Beta 获得访问权限。Claude Duet 是 Anthropic 面向协作式 AI 工作流设计的实验产品，支持多用户共享对话上下文与异步任务接力。',
    ),
    NewsItem(
        'OpenAI 发布九篇数学证明手稿：719 个结论中 300 个已用 Lean 形式化验证',
        'https://aibriefing.dev/story/2f1ee6f538ca/',
        'AI Briefing / OpenAI',
        'research',
        datetime(2026, 11, 28, tzinfo=timezone.utc),
        'OpenAI 一次性发布九篇涉及前沿数学问题的研究手稿，提出 719 个顶层结论，其中 300 个已完成 Lean 形式化证明验证。领域覆盖组合数学、代数几何与数论。这是 AI 辅助数学研究规模化验证的里程碑，但多位独立数学家表示仍在审查具体证明链的正确性。',
    ),
    NewsItem(
        'Google DeepMind 发布 Mass Spec Skills：Gemini 化学推理接入质谱数据库',
        'https://sharedsapience.substack.com/p/the-century-report-november-28-2026',
        'Google DeepMind',
        'research',
        datetime(2026, 11, 28, tzinfo=timezone.utc),
        'Google DeepMind 推出 Mass Spec Skills，将 Gemini 的化学结构推理能力与质谱工具和数据库查询直接集成。用户可通过自然语言描述分子结构，系统自动完成质谱解析、数据库匹配和分子式推导，目标场景覆盖药物发现与环境污染物鉴定。',
    ),
    NewsItem(
        'DeepSeek 开源首个 IMO 金牌级数学模型，采用 Apache 2.0 许可',
        'https://techcrunch.com/category/artificial-intelligence/',
        'DeepSeek / TechCrunch',
        'industry',
        datetime(2026, 11, 28, tzinfo=timezone.utc),
        'DeepSeek 正式开源其首个在国际数学奥林匹克（IMO）题目上达到金牌水平的数学推理模型，并以 Apache 2.0 许可证发布。模型参数量约 27B，压缩后约 5.9GB，可在消费级 GPU 上本地运行。这是继 R2 之后 DeepSeek 在开源生态的又一重要动作，引发社区对本地部署数学模型的广泛讨论。',
    ),
    NewsItem(
        '英伟达暂停向东南亚四国出口 AI 服务器，出口管制持续收紧',
        'https://techcrunch.com/category/artificial-intelligence/',
        'TechCrunch',
        'industry',
        datetime(2026, 11, 27, tzinfo=timezone.utc),
        '受美国出口管制政策升级影响，英伟达已暂停向东南亚四国出口高端 AI 服务器，涉及搭载 H100/H200 等受限芯片的产品线。该措施被认为是美国政府防止先进算力"迂回"流向限制地区的最新举措，可能影响多个正在扩张 AI 基础设施的新兴市场国家计划。',
    ),
    NewsItem(
        'AI 成 Fed 金融稳定调查中被引用最多的风险，占比达 87%',
        'https://finance.yahoo.com/technology/ai/',
        'Yahoo Finance / Federal Reserve',
        'industry',
        datetime(2026, 11, 27, tzinfo=timezone.utc),
        '美联储最新金融稳定调查显示，87% 的受访金融机构将 AI 相关风险列为主要系统性威胁，首次超越地缘政治与利率风险成为头号关切。报告指出 AI 模型的不透明性、集中化依赖和快速迭代周期是主要担忧来源，监管框架滞后于技术演进速度的问题引发广泛关注。',
    ),
]

# --- 论文 ---
papers = [
    Paper(
        'ShiftRAG: Bypassing the Textual Bottleneck via Decoupled Learning and Continuous Soft Tokens',
        'https://arxiv.org/list/cs.CL/current',
        '2611.shiftrag',
        ['arXiv Authors'],
        '被 NeurIPS 2026 收录。提出 ShiftRAG 框架，通过解耦检索与生成学习过程，并引入连续软 Token 表示，绕过传统 RAG 中文本瓶颈带来的信息压缩损失。在多个知识密集型问答基准上相比基线 RAG 系统提升了 8–12 个百分点，同时大幅降低检索延迟。',
        ['cs.CL', 'cs.IR'],
        datetime(2026, 11, 20, tzinfo=timezone.utc),
        None,
    ),
    Paper(
        'Proactive Defense Benchmark against Deepfake Generation',
        'https://arxiv.org/list/cs.LG/recent',
        '2611.deepfake-bench',
        ['arXiv Authors'],
        '被 ICML 2026 接收。首个专门针对主动防御（而非检测）深度伪造的系统性基准测试。评估了 14 种防御策略在音频、视频和静态图像三类模态上的表现，发现主动扰动方法在自适应攻击下比被动检测脆弱 3 倍。为下一代防深伪系统提供了标准化评测框架。',
        ['cs.LG', 'cs.CV'],
        datetime(2026, 11, 22, tzinfo=timezone.utc),
        None,
    ),
    Paper(
        'Auditing AI Peer Reviewers: A Benchmark on Real Scientific Papers',
        'https://arxiv.org/abs/2611.17052',
        '2611.17052',
        ['arXiv Authors'],
        '构建首个以真实科学论文为测试集的 AI 审稿人评测基准，覆盖 NeurIPS、ICML 和 ICLR 三大顶会的共 2,400 篇投稿。研究发现主流 LLM 审稿人在技术错误识别上召回率仅 38%，但在写作质量评分方面与人类审稿人高度相关（r=0.72）。为学术界讨论 AI 审稿边界提供了实证依据。',
        ['cs.LG', 'cs.AI'],
        datetime(2026, 11, 25, tzinfo=timezone.utc),
        None,
    ),
    Paper(
        'ReproBridge: Building Reproducibility into ML Research Artifacts',
        'https://arxiv.org/abs/2611.08452',
        '2611.08452',
        ['arXiv Authors'],
        '提出 ReproBridge 框架，将可重复性约束直接嵌入 ML 研究代码库的设计流程。通过自动追踪超参数依赖图、锁定随机种子链和生成标准化实验卡，显著降低论文结果复现所需人工成本。在 50 个公开 ML 项目上的实验表明，ReproBridge 能将平均复现时间从 14 小时压缩至 2.3 小时。',
        ['cs.LG', 'cs.SE'],
        datetime(2026, 11, 18, tzinfo=timezone.utc),
        None,
    ),
    Paper(
        'The Emerging AI Paper-Review Arms Race: Adversarial Co-Evolution in Scholarly Publishing',
        'https://arxiv.org/pdf/2609.07713',
        '2609.07713',
        ['arXiv Authors'],
        '从博弈论角度分析 AI 生成论文与 AI 审稿之间的共演化动态，发现两者已进入"军备竞赛"模式：生成器持续优化以规避检测，审稿器则不断强化对生成痕迹的识别。研究警示学术界：若不引入人类监督的不可绕过节点，这一正反馈循环将导致科学文献质量加速下滑。',
        ['cs.AI', 'cs.DL'],
        datetime(2026, 9, 7, tzinfo=timezone.utc),
        None,
    ),
]

# --- 大牛动态 ---
updates = [
    InfluencerUpdate(
        'Simon Willison', 'Blog',
        '在个人博客记录了多条 AI 技术动态：一是分析 Anthropic 由 AI Agent 主导完成 Rust 重写项目的工程实践报告，援引 Werner Vogels 的客座文章，指出这代表 LLM 辅助基础设施变更的新里程碑；二是回顾了近期涌现的 MCP 生态工具，重点提及 MCP Tasks 进入 GA 对开发者工作流的影响。',
        'https://simonwillison.net/',
        datetime(2026, 11, 28, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'The Century Report', 'Blog',
        '发布 2026-11-28 每日 AI 要闻摘要，重点报道 Anthropic MCP 新功能 GA 发布、OpenAI 数学证明手稿发布以及 Google DeepMind Mass Spec Skills，并附带对 AI 监管收紧（美国出口管制、比利时数据中心许可证暂停）两条政策线索的背景解读。',
        'https://sharedsapience.substack.com/p/the-century-report-november-28-2026',
        datetime(2026, 11, 28, tzinfo=timezone.utc),
    ),
    InfluencerUpdate(
        'AI Briefing', 'Blog',
        '在每日简报中指出 OpenAI 的数学手稿发布与 DeepSeek IMO 金牌模型开源在同一周期出现，认为这标志着 AI 在形式化数学领域的竞争已从单点突破进入系统性布局阶段。同时分析了英伟达出口管制对东南亚 AI 算力格局的潜在连锁影响。',
        'https://aibriefing.dev/',
        datetime(2026, 11, 28, tzinfo=timezone.utc),
    ),
]

# --- GitHub 热门 ---
github = [
    GithubProject(
        'obra/superpowers',
        'https://github.com/obra/superpowers',
        'Agentic skills framework for Claude Code and other AI coding assistants. GitHub Explore featured repo; consistently top-5 trending throughout November 2026.',
        329000, 28700, 'Perl', 160, [],
    ),
    GithubProject(
        'anthropics/skills',
        'https://github.com/anthropics/skills',
        'Official public repository for Anthropic Agent Skills. Reached 201.5k stars in November 2026 after MCP Tasks GA announcement.',
        201500, 14200, 'TypeScript', 220, [],
    ),
    GithubProject(
        'debpalash/VoiceStudio',
        'https://github.com/debpalash/VoiceStudio',
        'Real-time voice AI platform for speech synthesis, voice cloning, and streaming TTS. Leads the AI Voice category by star velocity in November 2026.',
        118400, 9900, 'Python', 580, [],
    ),
    GithubProject(
        'patchy631/ai-engineering-hub',
        'https://github.com/patchy631/ai-engineering-hub',
        '93+ hands-on AI engineering tutorials covering RAG, agents, multimodal pipelines and production deployment. One of the fastest-growing educational AI repos this month.',
        40600, 5250, 'Jupyter Notebook', 88, [],
    ),
    GithubProject(
        'elementalsouls/Claude-BugHunter',
        'https://github.com/elementalsouls/Claude-BugHunter',
        'Automated bug hunting skill for Claude Code. Runs static analysis, fuzzing and AI-powered code review in one workflow. #1 fastest-growing AI skills repo in November 2026.',
        20900, 1920, 'TypeScript', 275, [],
    ),
]

filename, content = generate_jekyll_post(news, papers, updates, github)
out_path = f'/home/user/ai-daily-news/reports/{filename}'
import os
os.makedirs('/home/user/ai-daily-news/reports', exist_ok=True)
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(content)
print(f'Jekyll 文章已生成：{filename}')
print(f'字符数：{len(content)}')
print(f'输出路径：{out_path}')
