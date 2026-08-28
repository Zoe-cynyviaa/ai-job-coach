import os
import json

from core.llm import llm



BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)



PROMPT_PATH = os.path.join(
    BASE_DIR,
    "prompts",
    "resume_adapter_prompt.md"
)



RESUME_PATH = os.path.join(
    BASE_DIR,
    "resume",
    "base_resume.md"
)

CAREER_MEMORY_PATH = os.path.join(
    BASE_DIR,
    "resume",
    "career_memory.md"
)


RULES_PATH = os.path.join(
    BASE_DIR,
    "resume",
    "resume_rules.md"
)




def load_file(path):

    """
    读取文件
    """

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as f:

        return f.read()





def adapt_resume(job_profile):

    """
    Resume Adapter Workflow

    输入:
        job_profile

    内容:
        岗位画像

    包含:
        岗位目标
        核心能力
        ATS关键词
        简历优化方向


    输出:
        岗位定制简历
    """


    # 1. 加载候选人事实库

    resume_memory = load_file(
        RESUME_PATH
    )

    # 1.1 加载补充经历事实库

    career_memory = load_file(
        CAREER_MEMORY_PATH
    )

    # 2. 加载简历规则

    resume_rules = load_file(
        RULES_PATH
    )



    # 3. 加载Prompt

    prompt = load_file(
        PROMPT_PATH
    )



    # 4. 构造Prompt

    final_prompt = prompt.format(

        job_profile=json.dumps(
            job_profile,
            ensure_ascii=False,
            indent=2
        ),

        resume_memory=resume_memory,

        career_memory=career_memory,

        resume_rules=resume_rules

    )



    # 5. 调用模型

    response = llm.invoke(
        final_prompt
    )


    return response.content





if __name__ == "__main__":


    # 测试岗位画像

    test_job_profile = {


        "company":

        "Anker",



        "position":

        "AI项目运营实习生",



        "job_goal":

        "通过用户场景调研和AI工具应用推动产品体验优化",



        "core_capabilities":

        [

            "用户场景调研",

            "流程梳理",

            "项目推进",

            "AI工具应用"

        ],



        "ats_keywords":

        [

            "AI工具",

            "Vibe Coding",

            "用户研究",

            "PRD",

            "Demo",

            "产品迭代"

        ],



        "resume_focus":

        [

            "突出MindShell用户调研和产品迭代经历",

            "突出AI工具实践",

            "突出项目推进闭环"

        ]

    }



    result = adapt_resume(
        test_job_profile
    )



    print(
        "\n======岗位定制简历======\n"
    )


    print(result)