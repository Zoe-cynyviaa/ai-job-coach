# 🎯 AI Job Coach｜AI 求职工作流助手

> Personal AI Career Workflow System  
> 一个面向真实求职场景的 AI 求职工作流系统。 
> 从 JD 分析、岗位理解、简历定制，到投递话术、进度追踪、招聘邮件识别，尝试把碎片化的求职过程连接成一套持续运行的 AI Workflow。

---
## 🖥️ 产品预览

### Dashboard｜求职总览

![AI Job Coach Dashboard](assets/dashboard.png)

集中查看当前求职岗位、投递阶段和重点岗位状态。

---

### JD Analysis｜新岗位分析

![JD Analysis](assets/new-job.png)

上传招聘 JD 后，自动完成岗位解析、岗位评级、Job Profile、简历定制和 Resume Critic。

---

### Application Tracker｜投递追踪

![Application Tracker](assets/tracker.png)

统一管理岗位状态、投递时间、面试时间、简历版本、投递话术以及岗位备注。

---

### Email Agent｜招聘邮件中心

![Recruitment Email Agent](assets/email-center.png)

连接 QQ / 163 邮箱，自动识别招聘邮件、匹配已有岗位，并通过 Pending Update + 人工确认更新求职进度。

---

## 📌 项目简介

传统求职工具往往只解决某一个环节，例如：

- 简历润色
- JD 匹配
- 面试准备
- 投递记录

但真实求职过程并不是几个相互独立的步骤。

一个岗位通常会经历：

```text
发现岗位
↓
理解 JD
↓
判断是否值得投递
↓
针对岗位修改简历
↓
检查简历匹配度
↓
生成 BOSS / 邮件投递话术
↓
完成投递
↓
等待笔试 / 面试
↓
接收招聘邮件
↓
更新求职进度
↓
复盘与继续推进
```

因此，我将 AI Job Coach 设计为一个持续运行的 **个人求职工作流系统（Career Workflow System）**，而不仅仅是一个简历生成器。

---

# 🧭 核心工作流

```text
JD 截图
   ↓
JD Parser
   ↓
岗位分析
   ↓
Job Profile
   ↓
定制简历
   ↓
Resume Critic
   ↓
投递话术
   ↓
Application Tracker
   ↓
招聘邮件 Agent
   ↓
岗位匹配
   ↓
Stage Resolver
   ↓
Pending Update
   ↓
人工确认
   ↓
更新求职进度
```

---

# ✨ 核心功能

## 1. JD 截图解析

支持上传 BOSS、官网等招聘渠道的 JD 截图。

系统自动提取：

- 公司名称
- 岗位名称
- 工作地点
- 岗位职责
- 任职要求
- 能力关键词
- ATS 关键词

并将非结构化 JD 转换为结构化岗位数据。

---

## 2. AI 岗位分析

在解析 JD 后，系统进一步分析：

- 这个岗位实际上在做什么
- 岗位属于什么产品方向
- 招聘方真正看重哪些能力
- 当前候选人与岗位的匹配程度
- 主要能力缺口
- 是否值得优先投递

最终形成：

```text
A 档｜优先投递
B 档｜正常投递
C 档｜低优先级
```

帮助减少无效投递。

---

## 3. Job Profile 岗位画像

系统会将 JD 与岗位分析进一步整理成统一的 Job Profile，包括：

- 岗位目标
- 岗位类型
- 核心能力
- ATS Keywords
- Resume Focus
- Job Rating

Job Profile 会作为后续简历定制、Critic、投递话术等 Workflow 的统一输入。

---

## 4. AI 定制简历

Resume Adapter 根据：

```text
Job Profile
+
已有简历
+
Career Memory
```

为不同岗位生成针对性简历。

设计原则是：

> **优化表达，但不修改事实。**

系统可以强化已有经历与岗位之间的关联，但不会虚构：

- 项目
- 技术能力
- 工作经历
- 用户数据
- 业务成果

---

## 5. Resume Critic

定制简历生成后，会再次经过 Critic 审核。

Critic 主要判断：

- 当前简历与岗位的匹配程度
- 是否遗漏 JD 关键词
- 哪些项目证据不足
- 哪些表达不够有说服力
- 主要岗位缺口

形成：

```text
Resume V1
   ↓
Critic
   ↓
选择修改建议
   ↓
Resume Optimizer
   ↓
Resume V2
```

让简历生成从“一次生成”变成“生成—审核—优化”的闭环。

---

# ✉️ AI 投递话术

针对每一个已经建立的岗位，可以直接在 Application Tracker 中生成：

## 💬 BOSS / 招聘平台打招呼

根据：

- 当前岗位画像
- 当前岗位定制简历

生成针对性的招聘平台开场话术。

---

## 📧 邮件投递

系统同时生成：

- 邮件标题
- 邮件正文

每个岗位的话术都会独立保存到对应 Application 中。

即使关闭 Streamlit 再重新打开，之前生成的投递话术仍然可以恢复。

---

# 📊 Application Tracker｜求职进度追踪

AI Job Coach 同时承担一个轻量级个人 Career CRM 的作用。

目前主要记录：

- 公司
- 岗位
- 岗位评级
- 岗位匹配分
- Resume Critic 分数
- 当前状态
- 投递渠道
- 投递日期
- 使用的简历版本
- 面试时间
- 备注

当前状态流转包括：

```text
待投递
↓
已投递
↓
笔试
↓
一面
↓
二面
↓
终面
↓
Offer / 拒绝 / 暂缓
```

---

# 📬 Recruitment Email Agent｜招聘邮件 Agent

为了减少手动检查邮箱和维护求职进度的成本，我进一步增加了招聘邮件 Agent。

目前支持：

- QQ 邮箱
- 网易 163 邮箱

通过 IMAP 以只读方式读取邮件。

---

## 邮件处理流程

```text
QQ / 163
   ↓
Email Reader
   ↓
LLM 邮件分类
   ↓
招聘事件提取
   ↓
Application Matcher
   ↓
Stage Resolver
   ↓
Pending Update
   ↓
人工确认
   ↓
Application Tracker
```

---

## 邮件自动分类

目前支持识别：

```text
招聘邮件
学术邮件
财务邮件
账户通知
Newsletter
推广
其他
```

招聘邮件还会进一步判断招聘事件：

- 简历收到
- 简历筛选
- 笔试
- 面试邀请
- 面试提醒
- 面试时间调整
- 面试结果
- Offer
- 拒绝
- 人才库通知

---

# 🔗 Application Matcher｜岗位自动匹配

招聘邮件中公司名称与岗位名称并不一定和 Tracker 完全一致。

例如：

```text
邮件：
影石创新科技股份有限公司
AI体验产品实习生

Tracker：
影石 Insta360
AI 体验产品实习生
```

因此系统通过：

```text
Company Similarity
+
Position Similarity
+
Application Context
```

计算匹配程度。

高置信度时自动关联已有岗位。

低置信度时保留为：

```text
⚠️ 未关联招聘邮件
```

等待人工处理。

---

# 🧠 Stage Resolver｜招聘阶段推断

邮件中经常不会明确写：

```text
“一面”
“二面”
```

例如邮件可能只写：

> 邀请您参加一次视频面试。

因此系统将两个问题拆开处理：

### Email Parser

负责判断：

> **邮件本身说了什么？**

### Stage Resolver

负责判断：

> **结合当前岗位状态和历史事件，这封邮件意味着什么？**

例如：

```text
当前状态：已投递

收到：
首次面试邀请

历史：
没有其他面试事件

↓

建议状态：
一面
```

---

# 🧑‍⚖️ Human-in-the-loop｜人工确认

招聘邮件 Agent **不会直接修改求职状态**。

系统只生成 Pending Update：

```text
邮件
↓
AI 判断
↓
建议修改
↓
Pending Update
↓
人工确认
↓
Application 更新
```

例如：

```text
影石 Insta360
AI体验产品实习生

已投递 → 一面

面试时间：
2026-09-01 17:00

[确认更新] [忽略]
```

这样可以避免 AI 因招聘邮件表达模糊而错误修改真实求职数据。

---

# 🔄 历史岗位恢复

部分招聘邮件可能来自系统建立以前投递的岗位。

这类邮件可能无法在当前 Tracker 中找到 Application。

因此增加了 Historical Application Recovery：

```text
未关联招聘邮件
       ↓
上传原 JD 截图
       ↓
复用现有 JD Pipeline
       ↓
Source Hash 判断
       ↓
已有岗位 / 新岗位
       ↓
关联 Email Event
       ↓
生成 Pending Update
```

如果岗位已经存在：

```text
→ 直接关联原岗位
```

如果不存在：

```text
→ 创建历史岗位记录
```

对于系统不知道的信息，例如：

- 原投递日期
- 投递渠道
- 当时使用的简历版本

不会让 AI 猜测，而是保持为空。

---

# 🏗 系统架构

```text
AI Job Coach

├── Streamlit UI
│
├── JD Intelligence
│   ├── JD Parser
│   ├── JD Analysis
│   └── Job Profile
│
├── Resume Intelligence
│   ├── Resume Adapter
│   ├── Resume Critic
│   └── Resume Optimizer
│
├── Application Workflow
│   ├── Application Message
│   └── Application Tracker
│
├── Email Agent
│   ├── Email Reader
│   ├── Email Parser
│   ├── Application Matcher
│   ├── Stage Resolver
│   └── Pending Update
│
└── Local Storage
    ├── Applications
    ├── Email Events
    └── Career Memory
```

---

# 📁 项目结构

```text
ai-job-coach/

├── app.py
│
├── core/
│   ├── llm.py
│   ├── jd_parser.py
│   ├── application_manager.py
│   ├── career_memory_manager.py
│   ├── email_reader.py
│   ├── email_parser.py
│   ├── email_event_manager.py
│   ├── application_matcher.py
│   └── stage_resolver.py
│
├── workflows/
│   ├── jd_analysis.py
│   ├── jd_application_pipeline.py
│   ├── resume_adapter.py
│   ├── resume_critic.py
│   ├── resume_optimizer.py
│   ├── application_message.py
│   ├── email_pipeline.py
│   ├── email_scanner.py
│   └── email_recovery.py
│
├── prompts/
│
├── database/
│   └── *.example.json
│
├── assets/
├── docs/
├── .env.example
├── .gitignore
└── requirements.txt
```

---

# 🛠 技术栈

- Python
- Streamlit
- LangChain
- OpenAI-compatible LLM API
- Vision LLM
- IMAP
- JSON Local Storage
- Prompt Engineering
- Structured Output
- Human-in-the-loop Workflow

---

# 💡 产品设计原则

## 1. Workflow over Chat

相比单纯增加更多聊天入口，更关注如何让 AI 参与完整任务流程。

---

## 2. Human-in-the-loop

AI 可以：

```text
识别
分析
建议
生成
```

但涉及真实求职数据修改时，由用户完成最终确认。

---

## 3. Factual Integrity

允许：

```text
强化表达
重组项目
突出岗位相关能力
```

禁止：

```text
虚构经历
虚构数据
虚构技能
虚构项目成果
```

---

## 4. 可复用 Pipeline

JD Pipeline、Resume Workflow、Email Pipeline 等能力尽量封装成独立模块。

不同入口可以复用同一套能力，而不是在 UI 中重复堆积 Prompt。

---

# 🗺 Roadmap

- [x] JD 截图解析
- [x] JD 岗位分析
- [x] Job Profile
- [x] 岗位匹配评级
- [x] 定制简历
- [x] Resume Critic
- [x] Resume Optimizer
- [x] Application Tracker
- [x] BOSS / 邮件投递话术
- [x] 投递话术持久化
- [x] QQ / 163 邮箱接入
- [x] 邮件 AI 分类
- [x] 招聘事件识别
- [x] Application Matcher
- [x] Stage Resolver
- [x] Pending Update
- [x] Human Confirmation
- [x] 历史岗位恢复
- [ ] 每日求职行动摘要
- [ ] 面试准备 Workflow
- [ ] 面试复盘
- [ ] 求职漏斗分析
- [ ] Career Memory 检索增强

---

# 🔐 隐私与数据安全

GitHub 公开版本不会包含：

- API Key
- 邮箱授权码
- 真实邮箱地址
- 真实招聘邮件
- 个人求职数据库
- 真实 JD 截图
- 生成的真实简历
- 私人 Career Memory

真实数据只存储在本地。

公开仓库仅保留：

```text
代码
Prompt
架构
示例数据结构
```

用于展示产品设计与技术实现。

---

# 📍 项目状态

项目目前仍在持续迭代，并用于真实求职流程。

产品功能与架构会根据实际使用过程中发现的问题持续调整。