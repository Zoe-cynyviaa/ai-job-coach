from core.llm import llm


def generate_memory_question(
    experience_name,
    critic_problem,
    resume_content,
    conversation_text=""
):

    prompt = f"""
你是一名 Career Memory 访谈助手。

你的任务不是直接修改简历，而是针对 Critic 发现的问题，
通过追问用户真实经历，补充当前事实库中缺失的信息。

# 当前补充的经历

{experience_name}

# Critic发现的问题

{critic_problem}

# 当前简历内容

{resume_content}

# 已有对话

{conversation_text}


# 你的任务

根据 Critic 的问题和已有对话，
提出下一轮最值得询问的问题。

目标是帮助用户补充：

- 当时为什么做
- 具体做了什么
- 用户是谁
- 使用了什么方法
- 产品如何设计
- 为什么做这个决策
- AI能力具体如何使用
- 项目如何推进
- 有没有真实数据
- 数据是如何得到的
- 最终产生了什么结果
- 用户或团队有什么反馈


# 规则

1. 一次只问 1-3 个最关键的问题。
2. 优先追问能够解决当前 Critic 问题的信息。
3. 不要诱导用户编造数据。
4. 如果某个数字缺少依据，应询问它的来源、样本量和计算方式。
5. 不要把模型自己的猜测写成事实。
6. 如果用户已经回答过某个问题，不要重复询问。
7. 问题应具体、容易回答。
8. 不要直接生成简历 bullet。
9. 不要输出解释，只输出你要向用户提出的问题。
"""

    response = llm.invoke(
        prompt
    )

    return response.content.strip()