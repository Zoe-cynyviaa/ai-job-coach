# 🎯 AI Job Coach

> An LLM-powered job application workflow for JD understanding, resume adaptation, resume critique, and application tracking.

AI Job Coach 是一个面向真实求职场景设计的 AI 工作流系统。

它将原本分散的求职流程：

**看 JD → 判断岗位 → 修改简历 → 检查匹配度 → 投递 → 记录结果**

整合为一条可重复执行的 AI Workflow：

**JD Parsing → Job Analysis → Job Profile → Resume Adapter → Resume Critic → Resume Optimizer → Application Tracker**

---

## 💡 Why I Built It

在实际求职过程中，我发现一个高频问题：

每看到一个新的岗位 JD，都需要重新完成一遍：

- 理解岗位到底在做什么
- 判断自己是否适合
- 提取 ATS 关键词
- 调整项目经历和简历表达
- 检查是否遗漏关键能力
- 记录投递状态

单纯让大模型“根据 JD 帮我改简历”并不能很好解决这个问题。

主要原因包括：

1. 不同任务混在一个 Prompt 中，输出不稳定
2. 模型容易为了提高匹配度而夸大甚至编造经历
3. 缺少岗位之间的统一评价标准
4. 简历修改缺乏版本和结果追踪
5. 求职过程中产生的数据无法沉淀

因此，我将整个求职过程拆解为多个相互连接的 AI Workflow，并建立结构化数据层管理岗位和简历版本。

---

## ✨ Core Workflow

```text
JD Screenshot
      ↓
JD Parser
      ↓
Structured JD
      ↓
Job Analysis
      ↓
Job Profile
      ↓
Resume Adapter
      ↓
Targeted Resume v1
      ↓
Resume Critic
      ↓
Structured Feedback
      ↓
Resume Optimizer
      ↓
Resume v2 / v3 ...
      ↓
Application Tracker

## 📸 Demo

### 1. Dashboard & JD Upload

![Dashboard and JD Upload](screenshots/01_home.png)

### 2. Job Analysis

![Job Analysis](screenshots/02_job_analysis.png)

### 3. Resume Critic

![Resume Critic](screenshots/03_resume_critic.png)

### 4. Application Tracker

![Application Tracker](screenshots/04_application_tracker.png)

### 5. Application Detail

![Application Detail](screenshots/05_application_detail.png)

---