import json
import re

from core.llm import llm



def critic_resume(
    resume_content,
    jd_profile
):

    prompt = f"""

你是一名资深AI产品经理招聘专家。

请根据岗位JD和候选人简历进行审核。


岗位信息：

{jd_profile}



候选人简历：

{resume_content}



请严格输出JSON，不要输出任何解释文字：

{{
    "score": 0-100,

    "issues":[
        {{
            "problem":"",
            "suggestion":""
        }}
    ],

    "summary":""
}}



要求：

1. score表示岗位匹配程度

2. issues最多5条

3. 每条issue必须包含：
- 当前简历存在的问题
- 具体修改建议

4. 问题必须针对：
- 项目经历
- AI技术关键词
- 岗位匹配度
- 成果量化
- ATS关键词

5. suggestion必须可以直接用于简历优化

"""


    response = llm.invoke(
        prompt
    )


    content = response.content.strip()


    # 去掉markdown代码块
    if content.startswith("```"):

        content = content.replace(
            "```json",
            ""
        )

        content = content.replace(
            "```",
            ""
        )


    content = content.strip()



    # =========================
    # 清理模型可能返回的markdown
    # =========================

    content = content.strip()


    if "```json" in content:

        content = content.replace(
            "```json",
            ""
        ).replace(
            "```",
            ""
        )


    try:

        result = json.loads(
            content
        )


        return {

            "score": result.get(
                "score",
                None
            ),

            "issues": result.get(
                "issues",
                []
            ),

            "summary": result.get(
                "summary",
                ""
            )

        }



    except Exception:


        # 二次提取JSON

        match = re.search(
            r"\{.*\}",
            content,
            re.S
        )


        if match:

            try:

                result = json.loads(
                    match.group()
                )


                return {

                    "score": result.get(
                        "score",
                        None
                    ),

                    "issues": result.get(
                        "issues",
                        []
                    ),

                    "summary": result.get(
                        "summary",
                        ""
                    )

                }


            except:

                pass



        return {

            "score": None,

            "issues": [],

            "summary": "Critic解析失败"

        }