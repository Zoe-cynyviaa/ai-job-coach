import json
import re

import os
import hashlib
from datetime import datetime

from core.application_manager import (
    add_application,
    load_applications,
    update_application_metadata,
    find_application_by_source_hash
)

from core.llm import llm
from core.jd_parser import parse_jd_image

from workflows.jd_analysis import analyze_jd
from workflows.resume_adapter import adapt_resume
from workflows.resume_critic import critic_resume


# =========================================================
# 从 LLM 输出中提取 JSON
# =========================================================

def extract_json(text):

    if not text:
        return None

    text = text.strip()

    try:
        return json.loads(text)
    except Exception:
        pass

    match = re.search(
        r"```json\s*(\{.*?\})\s*```",
        text,
        re.S | re.I
    )

    if match:

        try:
            return json.loads(
                match.group(1)
            )
        except Exception:
            pass

    starts = [
        match.start()
        for match in re.finditer(
            r"\{",
            text
        )
    ]

    for start in reversed(
        starts
    ):

        candidate = text[
            start:
        ].strip()

        try:
            return json.loads(
                candidate
            )
        except Exception:
            continue

    return None


# =========================================================
# 建立 Job Profile
# 逻辑来自目前 app.py 中已经跑通的 build_job_profile
# =========================================================

def build_job_profile(
    jd_json,
    analysis_report
):

    prompt = f"""
你是一名AI求职助手。

请根据下面的结构化JD和岗位分析结果，
生成一个供简历优化Workflow使用的岗位画像。

只输出合法JSON，不要输出任何解释。

结构必须为：

{{
  "company": "",
  "position": "",
  "location": "",
  "plain_language_summary": "",
  "role_type": [],
  "job_goal": "",
  "core_capabilities": [],
  "ats_keywords": [],
  "resume_focus": [],
  "job_rating": {{
    "grade": "",
    "score": 0,
    "reason": "",
    "gaps": []
  }}
}}

字段要求：

company：
公司名称。

position：
岗位名称。

location：
工作地点。

plain_language_summary：
从岗位分析报告中提取“一句话说人话”的结论。
用1-2句话通俗说明这个岗位入职后大概率是在帮公司做什么。
必须与岗位分析报告保持一致，不要重新编造。
如果具体业务无法确认，可以保留“大概率”“可能”“基于JD判断”等表达。

role_type：
从岗位分析报告中提取1-2个岗位类型，例如：
["AI应用产品", "ToC产品"]

job_goal：
用一句话总结这个岗位真正需要解决的问题。

core_capabilities：
提取4-7项招聘方最看重的核心能力。

ats_keywords：
提取简历ATS应自然覆盖的关键词。

resume_focus：
结合候选人与岗位匹配分析，
总结3-5条简历表达应重点强化的方向。

禁止编造候选人的经历。

job_rating：
从岗位分析报告中提取投递评级。

grade：
A / B / C

score：
0-100整数

reason：
一句话说明为什么值得或不值得优先投递。

gaps：
最多3个主要岗位缺口。

必须与岗位分析报告中的投递决策和综合匹配分析保持一致，
不要重新生成一套不同结论。

---

结构化JD：

{json.dumps(
    jd_json,
    ensure_ascii=False,
    indent=2
)}

---

岗位分析：

{analysis_report}
"""

    response = llm.invoke(
        prompt
    )

    profile = extract_json(
        response.content
    )

    if profile:

        return profile


    # JSON 解析失败时兜底
    return {

        "company":
            jd_json.get(
                "company",
                ""
            ),

        "position":
            jd_json.get(
                "position",
                ""
            ),

        "location":
            jd_json.get(
                "location",
                ""
            ),

        "plain_language_summary":
            "",

        "role_type":
            [],

        "job_goal":
            "",

        "core_capabilities":
            jd_json.get(
                "skills",
                []
            ),

        "ats_keywords":
            jd_json.get(
                "skills",
                []
            ),

        "resume_focus":
            [],

        "job_rating": {
            "grade": "",
            "score": 0,
            "reason": "",
            "gaps": []
        }

    }


# =========================================================
# JD → Resume → Critic 可复用 Pipeline
# =========================================================

def process_jd_application(
    image_path
):

    # 1. JD 截图解析
    jd_json = parse_jd_image(
        image_path
    )


    # 2. JD 分析
    analysis_report = analyze_jd(
        jd_json
    )


    # 3. Job Profile
    job_profile = build_job_profile(
        jd_json,
        analysis_report
    )


    # 4. 定制简历
    resume = adapt_resume(
        job_profile
    )


    # 5. Critic
    # 正确顺序：
    # resume_content → job_profile
    critic = critic_resume(
        resume,
        job_profile
    )


    critic_score = (
        critic.get(
            "score"
        )
        if isinstance(
            critic,
            dict
        )
        else None
    )


    return {

        "jd_json":
            jd_json,

        "analysis_report":
            analysis_report,

        "job_profile":
            job_profile,

        "resume":
            resume,

        "critic":
            critic,

        "critic_score":
            critic_score

    }

# =========================================================
# 文件工具
# =========================================================

def safe_filename(
    text
):

    text = re.sub(
        r'[<>:"/\\|?*]',
        "_",
        str(text or "")
    )

    text = text.strip()

    if not text:
        return "unknown"

    return text[:80]


def calculate_file_hash(
    file_path
):

    with open(
        file_path,
        "rb"
    ) as f:

        return hashlib.sha256(
            f.read()
        ).hexdigest()


def save_json_file(
    path,
    data
):

    with open(
        path,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            ensure_ascii=False,
            indent=2
        )


def save_text_file(
    path,
    content
):

    with open(
        path,
        "w",
        encoding="utf-8"
    ) as f:

        if isinstance(
            content,
            (dict, list)
        ):

            f.write(
                json.dumps(
                    content,
                    ensure_ascii=False,
                    indent=2
                )
            )

        else:

            f.write(
                str(content)
            )


# =========================================================
# 保存 Pipeline 结果并写入 Application
# =========================================================

def persist_jd_application(
    image_path,
    result,
    extra_metadata=None
):

    base_dir = os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )


    output_dir = os.path.join(
        base_dir,
        "outputs"
    )

    jd_report_dir = os.path.join(
        output_dir,
        "jd_reports"
    )

    job_profile_dir = os.path.join(
        output_dir,
        "job_profiles"
    )

    resume_dir = os.path.join(
        output_dir,
        "resumes"
    )

    critic_dir = os.path.join(
        output_dir,
        "critic"
    )


    for folder in [
        jd_report_dir,
        job_profile_dir,
        resume_dir,
        critic_dir
    ]:

        os.makedirs(
            folder,
            exist_ok=True
        )


    jd_json = result.get(
        "jd_json",
        {}
    )

    analysis_report = result.get(
        "analysis_report",
        ""
    )

    job_profile = result.get(
        "job_profile",
        {}
    )

    resume = result.get(
        "resume",
        ""
    )

    critic = result.get(
        "critic",
        {}
    )

    critic_score = result.get(
        "critic_score"
    )


    company = job_profile.get(
        "company",
        ""
    )

    position = job_profile.get(
        "position",
        ""
    )


    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )


    source_hash = calculate_file_hash(
        image_path
    )


    prefix = (
        f"{safe_filename(company)}_"
        f"{safe_filename(position)}_"
        f"{timestamp}"
    )


    # =====================================================
    # 1. 保存各种产物
    # =====================================================

    jd_json_path = os.path.join(
        jd_report_dir,
        f"{prefix}_jd.json"
    )

    jd_analysis_path = os.path.join(
        jd_report_dir,
        f"{prefix}_analysis.md"
    )

    job_profile_path = os.path.join(
        job_profile_dir,
        f"{prefix}_profile.json"
    )

    resume_path = os.path.join(
        resume_dir,
        f"{prefix}_resume.md"
    )

    critic_path = os.path.join(
        critic_dir,
        f"{prefix}_critic.json"
    )


    save_json_file(
        jd_json_path,
        jd_json
    )

    save_text_file(
        jd_analysis_path,
        analysis_report
    )

    save_json_file(
        job_profile_path,
        job_profile
    )

    save_text_file(
        resume_path,
        resume
    )

    save_json_file(
        critic_path,
        critic
    )


    # =====================================================
    # 2. 检查是否已有相同 JD
    # =====================================================

    existing_application = (
        find_application_by_source_hash(
            source_hash
        )
    )


    created_new = False


    if existing_application:

        application = (
            existing_application
        )


        # -----------------------------------------
        # 已有岗位：增加新的 Resume Version
        # -----------------------------------------

        resume_data = application.get(
            "resume",
            {}
        )

        if not isinstance(
            resume_data,
            dict
        ):

            resume_data = {
                "current": None,
                "versions": []
            }


        versions = list(
            resume_data.get(
                "versions",
                []
            )
        )


        version_name = (
            f"v{len(versions) + 1}"
        )


        versions.append(
            {
                "version":
                    version_name,

                "path":
                    resume_path,

                "created":
                    datetime.now().strftime(
                        "%Y-%m-%d"
                    ),

                "critic_score":
                    critic_score
            }
        )


        resume_metadata = {
            "current":
                resume_path,

            "versions":
                versions
        }


    else:

        application = add_application(
            job_profile,
            resume_path
        )

        created_new = True


        resume_metadata = (
            application.get(
                "resume",
                {}
            )
        )


    # =====================================================
    # 3. 更新完整岗位数据
    # =====================================================

    metadata = {

        "company":
            company,

        "position":
            position,

        "location":
            job_profile.get(
                "location",
                ""
            ),

        "jd": {

            **(
                application.get(
                    "jd",
                    {}
                )
                or {}
            ),

            "profile":
                job_profile,

            "keywords":
                job_profile.get(
                    "ats_keywords",
                    []
                )

        },

        "resume":
            resume_metadata,

        "source_hash":
            source_hash,

        "jd_image":
            image_path,

        "jd_json_file":
            jd_json_path,

        "jd_analysis_file":
            jd_analysis_path,

        "job_profile_file":
            job_profile_path,

        "critic_file":
            critic_path,

        "critic":
            critic,

        "critic_score":
            critic_score,

        "job_rating":
            job_profile.get(
                "job_rating",
                {}
            ),

        "updated_time":
            datetime.now().strftime(
                "%Y-%m-%d %H:%M"
            )

    }


    # =====================================================
    # 4. 外部场景可以覆盖部分字段
    #
    # 例如历史邮件补录：
    #
    # status = 笔试
    # source = email_recovery
    # source_email_event_id = xxx
    # =====================================================

    if extra_metadata:

        metadata.update(
            extra_metadata
        )


    update_application_metadata(
        application.get(
            "id"
        ),
        metadata
    )


    # =====================================================
    # 5. 重新读取最终结果
    # =====================================================

    applications = load_applications()


    final_application = next(
        (
            item
            for item in applications

            if str(
                item.get(
                    "id"
                )
            ) == str(
                application.get(
                    "id"
                )
            )
        ),
        application
    )


    return {

        "created_new":
            created_new,

        "application":
            final_application,

        "paths": {

            "jd_json":
                jd_json_path,

            "jd_analysis":
                jd_analysis_path,

            "job_profile":
                job_profile_path,

            "resume":
                resume_path,

            "critic":
                critic_path

        }

    }