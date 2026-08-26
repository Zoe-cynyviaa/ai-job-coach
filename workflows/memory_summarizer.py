from core.llm import llm


def summarize_memory(
    experience_name,
    critic_problem,
    conversation_text
):

    """
    将用户与 Job Coach 的补充经历对话
    总结成可以写入 Career Memory 的标准 Markdown
    """

    prompt = f"""
你是一名 Career Memory 整理助手。

你的任务不是优化简历，而是从用户与AI的对话中提取：

【用户真实提供或明确确认的职业经历事实】

这些信息将永久写入候选人的 Career Memory，
以后可能被用于生成不同岗位的简历。

因此真实性高于表达效果。

# 当前讨论的经历

{experience_name}


# Critic发现的问题

{critic_problem}


# 用户补充经历的对话

{conversation_text}


# 核心规则

1. 只能记录用户明确说过或明确确认的信息。

2. 禁止：
- 推测数据
- 编造项目成果
- 自动补充不存在的技术
- 自动推断商业结果
- 为了让简历更好看而修改事实

3. 如果用户明确表示某个数据只是估算、
不确定或没有统计依据，
必须放入：

### 未确认 / 不可用于简历的信息

不能把它当成真实成果。

4. 不要把AI提出的问题或建议当成用户事实。

5. 如果用户纠正了之前的说法，
以用户最后确认的内容为准。

6. 尽量保留具体：
- 项目背景
- 用户
- 问题
- 产品决策
- 用户研究
- 产品方案
- AI方案
- 技术实现
- 项目推进
- 数据
- 成果
- 反思

没有的信息不要强行生成章节。

7. 不要把内容直接压缩成简历bullet。
Career Memory应该比简历更加完整。

8. 输出Markdown，不要输出解释文字，
不要使用```代码块。


# 输出格式

## {experience_name}

### 本次补充来源
- Critic问题：...

### 新确认事实
- ...

### 产品 / 项目细节
- ...

### 数据与成果
- ...

### 可用于简历的证据
- ...

### 未确认 / 不可用于简历的信息
- ...

只保留有实际内容的章节。
"""

    response = llm.invoke(
        prompt
    )

    content = response.content.strip()

    content = content.replace(
        "```markdown",
        ""
    ).replace(
        "```md",
        ""
    ).replace(
        "```",
        ""
    )

    return content.strip()