# AI VOC to Growth Actions

[中文](#中文) · [English](#english)

将跨渠道 AI 产品用户声音转化为可追溯、可验证的产品体验与增长动作。

Turn cross-channel voice of customer for AI products into traceable, testable product-experience and growth actions.

---

## 中文

### 这是什么

`ai-voc-to-growth-actions` 是一个面向 AI 产品增长研究的 Codex Skill。它可以从公开网页、视频与评论、社交媒体、论坛、GitHub、应用商店、评测，以及经用户授权的访谈或内部资料中寻找 VOC，并把具体用户信号映射到：

- AI 产品体验问题；
- AARRR 增长环节；
- 可验证的产品与增长动作。

它关注的是“哪些反馈足以支持决策”，而不是简单统计声量、点赞量或正负面比例。

适用的 AI 产品类型包括：

- 消费级 AI 应用；
- AI 创作工具；
- Agent 产品；
- AI SaaS；
- 开发者工具与 API；
- 模型服务与部署平台；
- 企业 AI 产品。

本 Skill 不适用于普通消费品、非 AI 软件研究或通用社交舆情 Dashboard。

### 核心能力

- 根据产品、用户和决策目标自主生成跨渠道检索策略。
- 将原始候选、有效证据和排除项分开计数。
- 区分用户体验、独立评测、官方说法和平台事件。
- 区分用户明确提出的建议与根据真实摩擦推导的动作。
- 按“用户任务 × AI 体验维度 × 增长阶段”聚类。
- 在证据不足、来源失衡、角色冲突或需要授权时引入 Human-in-the-loop。
- 生成结构化 `evidence.csv` 与决策型 `brief.md`。
- 使用确定性脚本检查字段、枚举、链接、日期、JSON、重复、覆盖、饱和度及简报计数。

### 三道 Human-in-the-loop

#### 1. 研究任务书确认

检索前确认：

- AI 产品与产品类型；
- 目标用户或角色；
- 需要支持的产品或增长决策；
- 时间窗口；
- 有效证据目标数；
- 语言与地域；
- 竞品、替代方案和排除范围；
- 建议的数据来源组合。

如果用户不确定样本预算，可选择：

- 快速扫描：20 条有效证据；
- 标准研究：50 条有效证据；
- 深度研究：100 条有效证据。

这些数字是工作量预算，不代表统计显著性或总体代表性。

#### 2. 条件式中期确认

出现以下情况时暂停并请用户决策：

- 两轮检索后，有效证据不足目标的 50%；
- 样本过度集中于单一平台、作者或用户角色；
- 不同角色的证据发生会影响建议的冲突；
- 需要扩大语言、地域、时间、渠道或研究边界；
- 需要登录态、连接器、私有文件或内部资料；
- 主题提前饱和但尚未达到目标；
- 重要结论主要依赖官方信息、失效链接或未经验证的能力声明。

#### 3. 增长动作确认

正式交付前，先展示核心用户信号、AI 体验问题、漏斗影响、动作草案、证据强弱、反例和未知项。用户确认前，产物保持 draft 状态。

### 什么算有效证据

一条证据必须同时满足：

1. 直接涉及目标 AI 产品或明确纳入的同类决策；
2. 包含具体任务、体验、对比、行为、数字、失败案例或明确诉求；
3. 能映射到产品或增长决策；
4. 证据强度为 T1 或 T2；
5. 有可回溯的直接来源；
6. 不是重复转载；
7. 不是官方公告、平台事件或纯情绪表达。

证据分级：

- `T1`：一手且可复现或可直接检查；
- `T2`：具体的一手体验，但不足以完整复现；
- `T3`：立场、模糊描述、二手说法或证据不足。

官方资料可以作为背景记录，但不会进入用户意见的有效样本数。

### 支持的数据来源

- 视频、字幕、创作者内容和观众评论；
- 社交媒体帖子、回复与引用；
- Reddit、论坛与产品社区；
- GitHub Issue、Discussion 和 Comment；
- 应用商店与软件市场评论；
- 独立评测、产品比较与 Benchmark；
- 经授权的访谈、问卷、客服记录和内部文件。

Skill 会优先使用可用的专用连接器或 API，其次使用 Web 或 Browser。公开来源可以在已确认范围内自主检索；登录态、连接器和非公开数据必须先说明用途并获得授权。

### 默认交付物

默认写入：

```text
voc-research/<subject>-<date>/
├── evidence.csv
└── brief.md
```

`evidence.csv` 保存逐条候选、直接来源、作者角色、使用场景、分类、质量门槛和排除原因。

`brief.md` 包含：

1. 决策摘要；
2. 研究范围与样本覆盖；
3. 用户细分与核心任务；
4. 核心 VOC 主题；
5. AI 体验问题到增长漏斗的映射；
6. 产品与增长动作；
7. 冲突、反例和未知项；
8. 实验与验证建议；
9. 方法与局限。

HTML、PPT、增长实验 Brief 等下游产物仅在用户明确提出时生成。

### 使用示例

在能够发现该 Skill 的 Codex 环境中调用：

```text
$ai-voc-to-growth-actions
为一款面向独立设计师的 AI 创作工具开展标准 VOC 研究。
研究最近 90 天的中英文公开反馈，支持我们决定如何改善首次价值实现和付费转化。
```

如果输入不完整，Skill 会先整理研究任务书，并请求确认时间窗口与有效证据目标数。

### 校验脚本

验证证据表：

```bash
python3 scripts/validate_evidence.py <output-dir>/evidence.csv
```

输出覆盖、冲突、饱和度和 HITL 信号，并核对简报计数：

```bash
python3 scripts/summarize_coverage.py \
  <output-dir>/evidence.csv \
  --brief <output-dir>/brief.md \
  --target 50 \
  --search-rounds 2 \
  --saturation-window 15
```

运行内置虚构数据自测：

```bash
python3 scripts/validate_evidence.py --self-test
python3 scripts/summarize_coverage.py --self-test
```

脚本只执行确定性校验、重复检测、统计与计数一致性检查，不代替模型判断洞察或决定产品优先级。

### 目录结构

```text
ai-voc-to-growth-actions/
├── SKILL.md
├── README.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── research-brief-and-hitl.md
│   ├── ai-voc-evidence-schema.md
│   ├── source-strategies.md
│   └── synthesis-and-growth-actions.md
└── scripts/
    ├── validate_evidence.py
    └── summarize_coverage.py
```

### 边界与局限

- 这是目的性 VOC 研究，不是概率抽样，不能外推为全体用户观点。
- 高互动量不等于高证据质量。
- 关键能力、竞品表现和 Benchmark 结论仍需要独立验证。
- Skill 不会绕过平台规则，不会自动发布内容、联系用户或修改外部系统。
- 未经授权，不会读取登录态、私有社区、内部资料或敏感用户数据。
- 当前目录是项目内的独立版本，不会自动安装或发布。

---

## English

### What it is

`ai-voc-to-growth-actions` is a Codex Skill for AI product growth research. It finds voice-of-customer evidence across public web sources, video and comments, social platforms, forums, GitHub, app stores, reviews, and user-authorized private material, then maps concrete user signals to:

- AI product-experience problems;
- AARRR growth stages;
- testable product and growth actions.

It asks “which feedback is strong enough to support a decision?” rather than merely counting mentions, engagement, or positive and negative sentiment.

Supported AI product categories include:

- consumer AI applications;
- AI creator tools;
- agent products;
- AI SaaS;
- developer tools and APIs;
- model-serving and deployment platforms;
- enterprise AI products.

The Skill is not intended for non-AI products, ordinary consumer research, or general-purpose social-listening dashboards.

### Core capabilities

- Generates a cross-channel search strategy from the product, users, and decision goal.
- Reports raw candidates, qualified evidence, and exclusions separately.
- Distinguishes user experience, independent evaluation, official claims, and platform events.
- Separates explicit user requests from actions inferred from observed friction.
- Clusters evidence by user task × AI experience dimension × growth stage.
- Introduces Human-in-the-loop decisions when evidence is sparse, concentrated, conflicting, or authorization-gated.
- Produces a structured `evidence.csv` and a decision-oriented `brief.md`.
- Uses deterministic scripts to validate fields, enums, URLs, dates, JSON, duplicates, coverage, saturation, and brief counts.

### Three Human-in-the-loop gates

#### 1. Research brief confirmation

Before retrieval, confirm:

- the AI product and product type;
- target users or roles;
- the product or growth decision to support;
- time window;
- qualified-evidence target;
- language and region;
- alternatives, competitors, and exclusions;
- proposed source mix.

When the user is unsure about research depth, offer:

- Quick scan: 20 qualified evidence rows;
- Standard study: 50 qualified evidence rows;
- Deep study: 100 qualified evidence rows.

These are workload budgets, not claims of statistical significance or population representativeness.

#### 2. Conditional mid-research confirmation

Pause for a user decision when:

- qualified evidence remains below 50% of the target after two distinct search rounds;
- one platform, author, or user role dominates the sample;
- role-level conflicts could change the recommendation;
- language, region, time, channel, or research scope may need expansion;
- the next useful source requires login state, a connector, private files, or internal data;
- themes saturate before the target is reached;
- a material conclusion relies mainly on official information, inaccessible links, or unverified capability claims.

#### 3. Growth action confirmation

Before final delivery, present the core signals, AI experience issues, funnel implications, draft actions, evidence strength, counterexamples, and unknowns. Artifacts remain drafts until the user confirms the action set.

### What counts as qualified evidence

Every qualified row must:

1. directly concern the target AI product or an explicitly included comparable decision;
2. contain a concrete task, experience, comparison, behavior, number, failure, or request;
3. map to an in-scope product or growth decision;
4. have T1 or T2 evidence strength;
5. retain a traceable direct source;
6. not duplicate or repost evidence already counted;
7. not be an official announcement, platform event, or attitude-only statement.

Evidence levels:

- `T1`: first-hand and reproducible or directly inspectable;
- `T2`: concrete first-hand experience without enough detail for full reproduction;
- `T3`: stance, vague description, second-hand claim, or insufficient evidence.

Official material may be retained as background context, but it never counts toward qualified user opinion.

### Supported sources

- videos, transcripts, creator content, and audience comments;
- social posts, replies, and quoted posts;
- Reddit, forums, and product communities;
- GitHub Issues, Discussions, and Comments;
- app-store and software-marketplace reviews;
- independent reviews, comparisons, and benchmarks;
- authorized interviews, surveys, support records, and internal files.

The Skill prefers an available purpose-built connector or API, then falls back to Web or Browser. Public sources can be researched autonomously within the confirmed scope. Login state, connectors, and non-public data require an explanation and user authorization first.

### Default deliverables

The default output is:

```text
voc-research/<subject>-<date>/
├── evidence.csv
└── brief.md
```

`evidence.csv` stores every candidate, direct source, author role, usage context, classification, quality gate, and exclusion reason.

`brief.md` contains:

1. Decision summary
2. Research scope and sample coverage
3. User segments and core jobs
4. Core VOC themes
5. AI experience-to-growth-funnel map
6. Product and growth actions
7. Conflicts, counterexamples, and unknowns
8. Experiments and validation
9. Method and limitations

HTML, slides, growth experiment briefs, and other downstream assets are generated only when explicitly requested.

### Usage example

Invoke the Skill in a Codex environment where it is discoverable:

```text
$ai-voc-to-growth-actions
Run a standard VOC study for an AI creator tool serving independent designers.
Review public English and Chinese feedback from the last 90 days to support decisions about time to first value and paid conversion.
```

If the request is incomplete, the Skill first drafts the research brief and asks the user to confirm the time window and qualified-evidence target.

### Validation scripts

Validate an evidence table:

```bash
python3 scripts/validate_evidence.py <output-dir>/evidence.csv
```

Summarize coverage, conflicts, saturation, and HITL signals, and verify brief counts:

```bash
python3 scripts/summarize_coverage.py \
  <output-dir>/evidence.csv \
  --brief <output-dir>/brief.md \
  --target 50 \
  --search-rounds 2 \
  --saturation-window 15
```

Run the built-in fictional-data self-tests:

```bash
python3 scripts/validate_evidence.py --self-test
python3 scripts/summarize_coverage.py --self-test
```

The scripts perform deterministic validation, duplicate detection, coverage statistics, and count-consistency checks. They do not replace model judgment for insight synthesis or product prioritization.

### Directory structure

```text
ai-voc-to-growth-actions/
├── SKILL.md
├── README.md
├── agents/
│   └── openai.yaml
├── references/
│   ├── research-brief-and-hitl.md
│   ├── ai-voc-evidence-schema.md
│   ├── source-strategies.md
│   └── synthesis-and-growth-actions.md
└── scripts/
    ├── validate_evidence.py
    └── summarize_coverage.py
```

### Boundaries and limitations

- This is purposive VOC research, not probability sampling; results cannot represent all users.
- High engagement does not imply strong evidence.
- Material capability, competitor, and benchmark claims still require independent verification.
- The Skill does not bypass platform rules, publish content, contact users, or modify external systems.
- It does not access login state, private communities, internal sources, or sensitive user data without authorization.
- This directory is a standalone project-local version and is not automatically installed or published.
