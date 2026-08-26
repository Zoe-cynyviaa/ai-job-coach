import os
import json
from datetime import datetime


from workflows.resume_adapter import adapt_resume
from workflows.resume_critic import critic_resume
from core.application_manager import add_application



BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)



OUTPUT_DIR = os.path.join(
    BASE_DIR,
    "outputs"
)


RESUME_DIR = os.path.join(
    OUTPUT_DIR,
    "resumes"
)


CRITIC_DIR = os.path.join(
    OUTPUT_DIR,
    "critic"
)


JD_DIR = os.path.join(
    OUTPUT_DIR,
    "jd_reports"
)



# 创建目录

for folder in [
    RESUME_DIR,
    CRITIC_DIR,
    JD_DIR
]:

    os.makedirs(
        folder,
        exist_ok=True
    )





def save_file(path, content):

    with open(
        path,
        "w",
        encoding="utf-8"
    ) as f:

        f.write(content)





def run_application_pipeline(job_profile):

    """
    一次完成：

    岗位画像
    ↓
    简历生成
    ↓
    简历审核
    ↓
    保存记录

    """



    company = job_profile["company"]

    position = job_profile["position"]



    date = datetime.now().strftime(
        "%Y%m%d"
    )



    # ===================
    # 1. 保存JD画像
    # ===================


    jd_path = os.path.join(

        JD_DIR,

        f"{company}_{position}_{date}.json"

    )


    save_file(

        jd_path,

        json.dumps(
            job_profile,
            ensure_ascii=False,
            indent=2
        )

    )



    print(
        "✅ JD画像保存完成"
    )



    # ===================
    # 2. 生成简历
    # ===================


    resume = adapt_resume(

        job_profile

    )



    resume_path = os.path.join(

        RESUME_DIR,

        f"{company}_{position}_{date}.md"

    )


    save_file(

        resume_path,

        resume

    )


    print(
        "✅ 简历生成完成"
    )



   # ===================
    # 3. Critic审核
    # ===================


    critic = critic_resume(

     job_profile,

     resume

    )


    critic_path = os.path.join(

     CRITIC_DIR,

        f"{company}_{position}_{date}_critic.md"

    )


    save_file(

        critic_path,

        critic

    )


    # 新增
    critic_score = None


    print(
         "✅ 简历审核完成"
     )



    # ===================
    # 4. 写入投递数据库
    # ===================

    from core.critic_parser import extract_score


    critic_score = extract_score(
        critic
    )

    print(
        "DEBUG critic_score:",
        critic_score
    )
    
    application = add_application(
        job_profile,

        resume_path,

        critic_score,

        critic_report=critic
        
    )



    print(
        "✅ 投递记录创建完成"
    )


    return application





if __name__ == "__main__":


    test_job_profile = {


        "company":

        "Anker",



        "position":

        "AI项目运营实习生",



        "job_goal":

        "通过AI工具和用户研究推动产品体验优化",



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

            "PRD",

            "Demo"

        ],



        "resume_focus":

        [

            "突出MindShell项目",

            "突出AI工具实践",

            "突出项目推进"

        ]

    }



    result = run_application_pipeline(

        test_job_profile

    )


    print("\n======投递记录======")

    print(result)