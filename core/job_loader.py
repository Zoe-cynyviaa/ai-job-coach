import os
import json


def read_text(path):

    if not path:
        return ""

    if not os.path.exists(path):
        return ""

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as f:
        return f.read()



def read_json(path):

    if not path:
        return {}

    if not os.path.exists(path):
        return {}

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as f:

        return json.load(f)



def load_job_detail(job):

    detail = {}

    detail["basic"] = job


    # JD分析

    detail["jd_analysis"] = read_text(
        job.get(
            "jd_analysis_file"
        )
    )


    # 岗位画像

    detail["job_profile"] = read_json(
        job.get(
            "job_profile_file"
        )
    )


    # Critic

    critic_file = job.get(
        "critic_file"
    )


    detail["critic_report"] = read_text(
        critic_file
    )


    # 简历

    resume = job.get(
        "resume",
        {}
    )


    if isinstance(
        resume,
        dict
    ):

        resume_path = resume.get(
            "current"
        )

    else:

        resume_path = resume


    detail["resume"] = read_text(
        resume_path
    )


    return detail