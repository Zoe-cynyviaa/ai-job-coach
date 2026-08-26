import os
import re
import json
import hashlib
from datetime import datetime

import streamlit as st

from core.job_loader import load_job_detail
from core.llm import llm
from core.jd_parser import parse_jd_image
from core.application_manager import (
    add_application,
    load_applications,
    update_application_metadata,
    find_application_by_source_hash
)
from core.career_memory_manager import (
    load_career_memory,
    append_career_memory
)

from workflows.memory_summarizer import (
    summarize_memory
)

from workflows.memory_interviewer import (
    generate_memory_question
)

from workflows.jd_analysis import analyze_jd
from workflows.resume_adapter import adapt_resume
from workflows.resume_critic import critic_resume
from workflows.resume_optimizer import optimize_resume


# =========================================================
# 基础路径
# =========================================================

BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

INPUT_DIR = os.path.join(
    BASE_DIR,
    "inputs",
    "jd_library"
)

OUTPUT_DIR = os.path.join(
    BASE_DIR,
    "outputs"
)

JD_REPORT_DIR = os.path.join(
    OUTPUT_DIR,
    "jd_reports"
)

JOB_PROFILE_DIR = os.path.join(
    OUTPUT_DIR,
    "job_profiles"
)

RESUME_DIR = os.path.join(
    OUTPUT_DIR,
    "resumes"
)

CRITIC_DIR = os.path.join(
    OUTPUT_DIR,
    "critic"
)


for folder in [
    INPUT_DIR,
    OUTPUT_DIR,
    JD_REPORT_DIR,
    JOB_PROFILE_DIR,
    RESUME_DIR,
    CRITIC_DIR,
]:
    os.makedirs(
        folder,
        exist_ok=True
    )


# =========================================================
# 页面设置
# =========================================================

st.set_page_config(
    page_title="AI Job Coach",
    page_icon="🎯",
    layout="wide"
)

st.title("🎯 AI Job Coach")

st.caption(
    "JD截图 → 岗位分析 → 定制简历 → 简历审核 → 投递追踪"
)


# =========================================================
# 工具函数
# =========================================================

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


    # =========================
    # 更新数据库
    # =========================

    old_versions = job.get(
        "resume",
        {}
    ).get(
        "versions",
        []
    )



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


def file_hash(file_bytes):

    return hashlib.sha256(
        file_bytes
    ).hexdigest()


def safe_filename(text):

    """
    清理Windows文件名中的非法字符
    """

    text = re.sub(
        r'[<>:"/\\|?*]',
        "_",
        text
    )

    text = text.strip()

    if not text:
        return "unknown"

    return text[:80]


def extract_json(text):

    """
    尝试从LLM输出中提取JSON
    """

    if not text:
        return None

    # 先尝试直接解析
    try:
        return json.loads(text)

    except Exception:
        pass

    # 尝试提取 ```json ... ```
    match = re.search(
        r"```json\s*(\{.*?\})\s*```",
        text,
        re.S
    )

    if match:

        try:
            return json.loads(
                match.group(1)
            )

        except Exception:
            pass

    # 尝试找最后一个JSON对象
    starts = [
        match.start()
        for match in re.finditer(
            r"\{",
            text
        )
    ]

    for start in reversed(starts):

        candidate = text[start:].strip()

        try:
            return json.loads(
                candidate
            )

        except Exception:
            continue

    return None


def build_job_profile(
    jd_json,
    analysis_report
):

    """
    将结构化JD + 岗位分析报告
    转换为Resume Adapter需要的岗位画像
    """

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

字段解释：

company:
公司名称。

position:
岗位名称。

location:
工作地点。

plain_language_summary:
从上面的岗位分析报告中提取“💡 一句话说人话”的结论。
用1-2句话通俗说明这个岗位入职后大概率是在帮公司做什么。
必须与岗位分析报告中的结论保持一致，不要重新编造。
如果具体业务无法确认，保留“大概率”“可能”“基于JD判断”等表述。

role_type:
从岗位分析报告中的“这个岗位更像哪类产品经理”提取1-2个岗位类型。
输出为数组，例如：
["AI应用产品", "ToC产品"]

job_goal:
用一句话总结这个岗位真正要解决的问题。

core_capabilities:
提取4-7项招聘方最看重的核心能力。

ats_keywords:
提取简历ATS应自然覆盖的关键词。

resume_focus:
结合候选人与岗位匹配分析，
总结3-5条简历表达应重点强化的方向。

禁止编造候选人的经历。

job_rating:
从上面的岗位分析报告中提取投递评级。

必须包含：

grade:
A / B / C

score:
0-100整数

reason:
一句话说明为什么值得或不值得优先投递。

gaps:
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

    # 如果模型JSON解析失败，提供基础fallback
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


def extract_critic_score(
    critic_text
):

    """
    从Critic报告中提取总评分
    """

    patterns = [

        r"总评分[^0-9]*(\d{1,3})\s*/\s*100",

        r"总评分[^0-9]*(\d{1,3})",

    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            critic_text
        )

        if match:

            score = int(
                match.group(1)
            )

            return max(
                0,
                min(
                    score,
                    100
                )
            )

    return None


def find_by_hash(
    source_hash
):

    applications = load_applications()

    for item in applications:

        if (
            item.get(
                "source_hash"
            )
            == source_hash
        ):
            return item

    return None


def find_same_job(
    company,
    position
):

    applications = load_applications()

    matches = []

    for item in applications:

        if (
            str(
                item.get(
                    "company",
                    ""
                )
            ).strip().lower()
            ==
            str(
                company
            ).strip().lower()
            and
            str(
                item.get(
                    "position",
                    ""
                )
            ).strip().lower()
            ==
            str(
                position
            ).strip().lower()
        ):

            matches.append(
                item
            )

    return matches




# =========================================================
# Session State
# =========================================================

if "latest_result" not in st.session_state:

    st.session_state.latest_result = None


# =========================================================
# 页面 Tabs
# =========================================================

tab_dashboard, tab_new, tab_tracker = st.tabs(
    [
        "🏠 Dashboard",
        "➕ 新岗位",
        "📊 投递追踪",
    ]
)

with tab_dashboard:

    st.title("🎯 AI Job Coach Dashboard")

    applications = load_applications()

    # ===============================
# 数据统计
# ===============================


total = len(
    applications
)


status_count = {}


for item in applications:

    status = item.get(
        "status",
        "未知"
    )

    status_count[status] = (
        status_count.get(
            status,
            0
        )
        + 1
    )


col1, col2, col3, col4 = st.columns(4)


with col1:

    st.metric(
        "岗位总数",
        total
    )


with col2:

    st.metric(
        "待投递",
        status_count.get(
            "待投递",
            0
        )
    )


with col3:

    interview_count = (
        status_count.get(
            "一面",
            0
        )
        +
        status_count.get(
            "二面",
            0
        )
        +
        status_count.get(
            "终面",
            0
        )
    )


    st.metric(
        "面试中",
        interview_count
    )


with col4:

    st.metric(
        "Offer",
        status_count.get(
            "Offer",
            0
        )
    )



st.divider()

# ===============================
# 最近岗位
# ===============================

st.subheader(
    "🔥 最近岗位"
)


for job in reversed(applications[-5:]):

    detail = load_job_detail(
        job
    )

    company = job.get(
        "company",
        ""
    )

    position = job.get(
        "position",
        ""
    )

    status = job.get(
        "status",
        "-"
    )


    # =========================
    # Critic评分
    # =========================

    critic_data = job.get(
        "critic",
        {}
    )


    if isinstance(
        critic_data,
        dict
    ):

        score = (
            critic_data.get(
                "score"
            )
            or
            job.get(
                "critic_score"
            )
            or
            "-"
        )

    else:

        score = (
            job.get(
                "critic_score"
            )
            or
            "-"
        )


    # =========================
    # 简历路径
    # =========================

    resume_data = job.get(
        "resume",
        {}
    )


    if isinstance(
        resume_data,
        dict
    ):

        resume_path = resume_data.get(
            "current",
            ""
        )

    else:

        resume_path = resume_data



    # =========================
    # 岗位卡片
    # =========================

    with st.expander(
    f"🏢 {company} | {position}"
):


        col1, col2, col3 = st.columns(3)


        with col1:

            st.metric(
                "状态",
                status
            )


        with col2:

            st.metric(
                "匹配评分",
                score
            )


        with col3:

            if resume_path:

                st.metric(
                    "简历",
                    "已生成"
                )

            else:

                st.metric(
                    "简历",
                    "暂无"
                )



        st.divider()
        # =========================
        # JD详情
        # =========================

        with st.expander(
            "📌 JD详情",
            expanded=False
        ):

            jd_detail = job.get(
                "jd",
                {}
            )


            profile = jd_detail.get(
                "profile",
                {}
            )


            st.markdown(
                "### 🏢 公司"
            )

            st.write(
                profile.get(
                    "company",
                    "-"
                )
            )


            st.markdown(
                "### 💼 岗位"
            )

            st.write(
                profile.get(
                    "position",
                    "-"
                )
            )


            st.markdown(
                "### 📍 地点"
            )

            st.write(
                profile.get(
                    "location",
                    "-"
                )
            )

            plain_language_summary = profile.get(
                "plain_language_summary",
                ""
            )

            role_type = profile.get(
                "role_type",
                []
            )


            if plain_language_summary:

                st.markdown(
                    "### 💡 一句话说人话"
                )

                st.info(
                    plain_language_summary
                )


            if role_type:

                st.markdown(
                    "### 🧭 岗位类型"
                )

                if isinstance(
                    role_type,
                    list
                ):

                    st.write(
                        " / ".join(
                            role_type
                        )
                    )

                else:

                    st.write(
                        str(role_type)
                    )

            st.markdown(
                "### 🎯 岗位目标"
            )

            st.write(
                profile.get(
                    "job_goal",
                    "-"
                )
            )


        # =========================
        # 岗位画像
        # =========================

        with st.expander(
            "🎯 岗位画像",
            expanded=False
        ):

            job_profile = job.get(
                "jd",
                {}
            ).get(
                "profile",
                {}
            )


            st.markdown(
                "### 核心能力"
            )


            for item in job_profile.get(
                "core_capabilities",
                []
            ):

                st.write(
                    "• " + item
                )


            st.markdown(
                "### ATS关键词"
            )


            keywords = job_profile.get(
                "ats_keywords",
                []
            )


            st.write(
                " · ".join(
                    keywords
                )
            )



        # =========================
        # Critic报告
        # =========================

        with st.expander(
            "🔍 Critic审核",
            expanded=False
        ):

            critic = job.get(
                "critic",
                {}
            )


            st.metric(
                "评分",
                critic.get(
                    "score",
                    "-"
                )
            )


            st.markdown(
                "### 总结"
            )

            st.write(
                critic.get(
                    "summary",
                    "-"
                )
            )


            st.markdown(
                "### 优化建议"
            )


            for issue in critic.get(
                "issues",
                []
            ):

                st.write(
                    "❌ "
                    +
                    issue.get(
                        "problem",
                        ""
                    )
                )

                st.write(
                    "✅ "
                    +
                    issue.get(
                        "suggestion",
                        ""
                    )
                )


        # =========================
        # 当前简历
        # =========================

        st.subheader(
            "📄 当前简历"
        )


        resume_content = ""


        if resume_path:


            if not os.path.isabs(
                resume_path
            ):

                resume_path = os.path.join(
                    BASE_DIR,
                    resume_path
                )


            if os.path.exists(
                resume_path
            ):


                with open(
                    resume_path,
                    "r",
                    encoding="utf-8"
                ) as f:

                    resume_content = f.read()



                with st.expander(
                    "展开查看简历内容",
                    expanded=False
                ):

                    st.markdown(
                        resume_content.replace(
                            "\\n",
                            "\n"
                        )
                    )


            else:

                st.warning(
                    "简历文件不存在"
                )


        else:

            st.info(
                "暂无简历文件"
            )



        # =========================
        # AI简历优化
        # =========================

        st.divider()


        st.subheader(
            "✨ AI简历优化"
        )


        st.write(
            "根据 Critic 分析结果，选择希望优化的问题："
        )


        selected_feedback = []


        issues = []


        if isinstance(
            critic_data,
            dict
        ):

            issues = critic_data.get(
                "issues",
                []
            )


        if issues:


            for idx, issue in enumerate(issues):


                problem = issue.get(
                    "problem",
                    ""
                )


                suggestion = issue.get(
                    "suggestion",
                    ""
                )


                checked = st.checkbox(
                    problem,
                    key=f"critic_issue_{job.get('id')}_{idx}"
                )


                if checked:

                    selected_feedback.append(
                        {
                            "problem": problem,
                            "suggestion": suggestion
                        }
                    )


        else:

            st.info(
                "当前Critic暂无结构化优化建议，请重新生成Critic分析"
            )

            if st.button(
                "🔄 重新生成 Critic",
                key=f"regenerate_critic_{job.get('id')}",
                width="stretch"
            ):

                from workflows.resume_critic import critic_resume

                with st.spinner(
                    "正在重新审核当前简历..."
                ):

                    regenerated_critic = critic_resume(
                        resume_content,
                        job.get(
                            "jd",
                            {}
                        ).get(
                            "profile",
                            {}
                        )
                    )

                    regenerated_score = regenerated_critic.get(
                        "score",
                        None
                    )

                    regenerated_issues = regenerated_critic.get(
                        "issues",
                        []
                    )

                    if regenerated_issues:

                        update_application_metadata(
                            job.get(
                                "id"
                            ),
                            {
                                "critic":
                                    regenerated_critic,

                                "critic_score":
                                    regenerated_score
                            }
                        )

                        st.success(
                            f"Critic重新生成完成，当前评分：{regenerated_score}"
                        )

                        st.rerun()

                    else:

                        st.error(
                            "Critic生成成功，但没有返回结构化优化建议，请再次尝试。"
                        )

                        st.json(
                            regenerated_critic
                        )

        # =========================
        # Career Memory 补充助手
        # =========================

        st.markdown(
            "#### 💬 补充真实经历"
        )

        with st.expander(
            "当 Critic 指出缺少数据、案例或事实时，在这里补充"
        ):

            job_id = str(
                job.get(
                    "id",
                    ""
                )
            )

            memory_chat_key = (
                f"memory_chat_{job_id}"
            )

            memory_context_key = (
                f"memory_context_{job_id}"
            )

            memory_summary_key = (
                f"memory_summary_{job_id}"
            )

            experience_name = st.text_input(
                "本次补充哪段经历？",
                placeholder="例如：AI Job Coach、MindShell、某段实习",
                key=f"memory_experience_name_{job_id}"
            )


            # -------------------------
            # 开始访谈
            # -------------------------

            if st.button(
                "🧠 开始经历补充",
                key=f"start_memory_chat_{job_id}",
                width="stretch"
            ):

                if not selected_feedback:

                    st.warning(
                        "请先勾选至少一个 Critic 问题"
                    )

                elif not experience_name.strip():

                    st.warning(
                        "请先填写本次补充的经历名称"
                    )

                else:

                    critic_problem_text = "\n\n".join(
                        [
                            (
                                f"问题：{item.get('problem', '')}\n"
                                f"建议：{item.get('suggestion', '')}"
                            )
                            for item in selected_feedback
                        ]
                    )

                    st.session_state[
                        memory_context_key
                    ] = {
                        "experience_name":
                            experience_name.strip(),

                        "critic_problem":
                            critic_problem_text
                    }

                    first_question = generate_memory_question(
                        experience_name=
                            experience_name.strip(),

                        critic_problem=
                            critic_problem_text,

                        resume_content=
                            resume_content,

                        conversation_text=""
                    )

                    st.session_state[
                        memory_chat_key
                    ] = [
                        {
                            "role": "assistant",
                            "content": first_question
                        }
                    ]

                    if memory_summary_key in st.session_state:

                        del st.session_state[
                            memory_summary_key
                        ]

                    st.rerun()


            # -------------------------
            # 展示已有对话
            # -------------------------

            if memory_chat_key in st.session_state:

                messages = st.session_state[
                    memory_chat_key
                ]

                st.divider()

                for message in messages:

                    with st.chat_message(
                        message.get(
                            "role",
                            "assistant"
                        )
                    ):

                        st.markdown(
                            message.get(
                                "content",
                                ""
                            )
                        )


                # -------------------------
                # 用户回答
                # -------------------------

                with st.form(
                    key=f"memory_answer_form_{job_id}",
                    clear_on_submit=True
                ):

                    memory_answer = st.text_area(
                        "补充你的真实经历",
                        placeholder=(
                            "直接按照真实情况回答即可。"
                            "没有数据可以明确说没有统计，不需要为了简历效果补数据。"
                        )
                    )

                    send_memory_answer = (
                        st.form_submit_button(
                            "发送回答"
                        )
                    )


                if send_memory_answer:

                    if not memory_answer.strip():

                        st.warning(
                            "请输入补充内容"
                        )

                    else:

                        messages.append(
                            {
                                "role": "user",
                                "content":
                                    memory_answer.strip()
                            }
                        )

                        conversation_text = "\n\n".join(
                            [
                                (
                                    "AI："
                                    + message["content"]
                                    if message["role"]
                                    == "assistant"

                                    else
                                    "用户："
                                    + message["content"]
                                )
                                for message in messages
                            ]
                        )

                        memory_context = (
                            st.session_state[
                                memory_context_key
                            ]
                        )

                        next_question = (
                            generate_memory_question(
                                experience_name=
                                    memory_context[
                                        "experience_name"
                                    ],

                                critic_problem=
                                    memory_context[
                                        "critic_problem"
                                    ],

                                resume_content=
                                    resume_content,

                                conversation_text=
                                    conversation_text
                            )
                        )

                        messages.append(
                            {
                                "role": "assistant",
                                "content": next_question
                            }
                        )

                        st.session_state[
                            memory_chat_key
                        ] = messages

                        st.rerun()


                # -------------------------
                # 信息补充完成
                # -------------------------

                if st.button(
                    "✅ 信息补充完成，生成总结",
                    key=f"summarize_memory_{job_id}",
                    width="stretch"
                ):

                    user_messages = [
                        message
                        for message in messages
                        if message.get(
                            "role"
                        ) == "user"
                    ]

                    if not user_messages:

                        st.warning(
                            "还没有补充任何真实经历信息"
                        )

                    else:

                        conversation_text = "\n\n".join(
                            [
                                (
                                    "AI："
                                    + message["content"]
                                    if message["role"]
                                    == "assistant"

                                    else
                                    "用户："
                                    + message["content"]
                                )
                                for message in messages
                            ]
                        )

                        memory_context = (
                            st.session_state[
                                memory_context_key
                            ]
                        )

                        with st.spinner(
                            "正在整理 Career Memory..."
                        ):

                            memory_summary = (
                                summarize_memory(
                                    experience_name=
                                        memory_context[
                                            "experience_name"
                                        ],

                                    critic_problem=
                                        memory_context[
                                            "critic_problem"
                                        ],

                                    conversation_text=
                                        conversation_text
                                )
                            )

                        st.session_state[
                            memory_summary_key
                        ] = memory_summary

                        st.rerun()


                # -------------------------
                # 总结预览
                # -------------------------

                if memory_summary_key in st.session_state:

                    st.divider()

                    st.markdown(
                        "##### 📝 待写入 Career Memory"
                    )

                    memory_summary = (
                        st.session_state[
                            memory_summary_key
                        ]
                    )

                    st.markdown(
                        memory_summary
                    )

                    confirm_col, cancel_col = (
                        st.columns(2)
                    )


                    with confirm_col:

                        if st.button(
                            "✅ 确认写入 Career Memory",
                            key=f"confirm_memory_{job_id}",
                            width="stretch"
                        ):

                            success = append_career_memory(
                                memory_summary
                            )

                            if success:

                                st.success(
                                    "已写入 resume/career_memory.md"
                                )

                            else:

                                st.error(
                                    "Career Memory 写入失败"
                                )


                    with cancel_col:

                        if st.button(
                            "取消本次总结",
                            key=f"cancel_memory_{job_id}",
                            width="stretch"
                        ):

                            del st.session_state[
                                memory_summary_key
                            ]

                            st.rerun()

        # =========================
        # 生成优化简历
        # =========================

        if st.button(
            "🚀 生成优化版简历",
            key=f"optimize_{job.get('id')}"
        ):


            if not selected_feedback:

                st.warning(
                    "请至少选择一个优化方向"
                )


            else:

                from workflows.resume_optimizer import optimize_resume


                optimized_resume = optimize_resume(
                    resume_content,
                    job.get(
                        "jd",
                        {}
                    ),
                    selected_feedback
                )


                optimized_key = (
                    f"optimized_resume_{job.get('id')}"
                )


                st.session_state[
                    optimized_key
                ] = optimized_resume



                # 保存v2

                optimized_filename = (
                    f"{safe_filename(company)}_"
                    f"{safe_filename(position)}_v2.md"
                )


                optimized_path = os.path.join(
                    RESUME_DIR,
                    optimized_filename
                )


                with open(
                    optimized_path,
                    "w",
                    encoding="utf-8"
                ) as f:

                    f.write(
                        optimized_resume
                    )



                # v2重新评分

                new_critic = critic_resume(
                    optimized_resume,
                    job.get(
                        "jd",
                        {}
                    ).get(
                        "profile",
                        {}
                    )
                )


                new_score = new_critic.get(
                    "score",
                    None
                )


                st.success(
                    f"优化完成，最新评分：{new_score}"
                )

                # =========================
                # 保存v2版本到数据库
                # =========================

                old_versions = job.get(
                    "resume",
                    {}
                ).get(
                    "versions",
                    []
                )


                old_versions.append(
                    {
                        "version": "v2",

                        "path":
                            optimized_path,

                        "created":
                            datetime.now().strftime(
                                "%Y-%m-%d"
                            ),

                        "critic_score":
                            new_score
                    }
                )


                update_application_metadata(

                    job.get(
                        "id"
                    ),

                    {

                        "resume": {

                            "current":
                                optimized_path,

                            "versions":
                                old_versions

                        },


                        "critic":
                            new_critic,


                        "critic_score":
                            new_score

                    }

                )



        # =========================
        # 展示优化结果
        # =========================


        optimized_key = (
            f"optimized_resume_{job.get('id')}"
        )


        if optimized_key in st.session_state:

            # 从 Session State 恢复优化后的简历
            optimized_resume = st.session_state[
                optimized_key
            ]

            st.divider()


            st.subheader(
                "✨ 优化版简历预览"
            )


            st.markdown(
                st.session_state[
                    optimized_key
                ]
            )


        
# =========================================================
# TAB 1：新岗位
# =========================================================

with tab_new:

    st.subheader(
        "上传岗位 JD"
    )

    uploaded_file = st.file_uploader(
        "上传 Boss / 官网等岗位截图",
        type=[
            "png",
            "jpg",
            "jpeg",
            "webp"
        ],
        help="上传岗位截图后，系统会自动解析JD并生成岗位定制简历。"
    )


    if uploaded_file:

        file_bytes = uploaded_file.getvalue()

        source_hash = file_hash(
            file_bytes
        )

        existing_by_hash = find_by_hash(
            source_hash
        )


        col_img, col_info = st.columns(
            [
                1,
                1
            ]
        )


        with col_img:

            st.image(
                file_bytes,
                caption=uploaded_file.name,
                use_container_width=True
            )


        with col_info:

            st.write(
                "**文件名：**",
                uploaded_file.name
            )

            st.write(
                "**图片指纹：**",
                source_hash[:12]
            )


            if existing_by_hash:

                st.warning(
                    "这张JD截图已经处理过。"
                )

                st.write(
                    "已有岗位：",
                    existing_by_hash.get(
                        "company",
                        ""
                    ),
                    existing_by_hash.get(
                        "position",
                        ""
                    )
                )

                st.write(
                    "当前状态：",
                    existing_by_hash.get(
                        "status",
                        ""
                    )
                )


        reanalyse = False

        if existing_by_hash:

            reanalyse = st.checkbox(
                "重新分析，并更新当前岗位"
            )


        can_process = (
            not existing_by_hash
            or reanalyse
        )


        if st.button(
            "🚀 开始分析并生成简历",
            type="primary",
            disabled=not can_process,
            use_container_width=True
        ):

            timestamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S"
            )

            extension = os.path.splitext(
                uploaded_file.name
            )[1].lower()

            if not extension:

                extension = ".png"


            image_filename = (
                f"{timestamp}_"
                f"{source_hash[:8]}"
                f"{extension}"
            )

            image_path = os.path.join(
                INPUT_DIR,
                image_filename
            )


            with open(
                image_path,
                "wb"
            ) as f:

                f.write(
                    file_bytes
                )


            try:

                progress = st.progress(
                    0
                )

                status_box = st.empty()


                # -----------------------------------------
                # 1. JD解析
                # -----------------------------------------

                status_box.info(
                    "① 正在识别JD截图..."
                )

                jd_json = parse_jd_image(
                    image_path
                )

                progress.progress(
                    20
                )


                company = jd_json.get(
                    "company",
                    "Unknown"
                )

                position = jd_json.get(
                    "position",
                    "Unknown"
                )


                # -----------------------------------------
                # 2. 检查同岗位历史
                # -----------------------------------------

                same_jobs = find_same_job(
                    company,
                    position
                )


                # -----------------------------------------
                # 3. JD分析
                # -----------------------------------------

                status_box.info(
                    "② 正在分析岗位匹配度..."
                )

                analysis_report = analyze_jd(
                    jd_json
                )

                progress.progress(
                    40
                )


                # -----------------------------------------
                # 4. 建立岗位画像
                # -----------------------------------------

                status_box.info(
                    "③ 正在生成岗位画像..."
                )

                job_profile = build_job_profile(
                    jd_json,
                    analysis_report
                )

                progress.progress(
                    55
                )


                # -----------------------------------------
                # 5. Resume Adapter
                # -----------------------------------------

                status_box.info(
                    "④ 正在生成岗位定制简历..."
                )

                resume = adapt_resume(
                    job_profile
                )

                progress.progress(
                    75
                )


                # -----------------------------------------
                # 6. Resume Critic
                # -----------------------------------------

                status_box.info(
                    "⑤ 正在审核简历..."
                )

                critic = critic_resume(
                    job_profile,
                    resume
                )

                critic_score = critic.get(
                    "score",
                    None
                )

                progress.progress(
                    90
                )


                # -----------------------------------------
                # 7. 保存文件
                # -----------------------------------------

                safe_company = safe_filename(
                    company
                )

                safe_position = safe_filename(
                    position
                )

                prefix = (
                    f"{safe_company}_"
                    f"{safe_position}_"
                    f"{timestamp}"
                )


                jd_json_path = os.path.join(
                    JD_REPORT_DIR,
                    f"{prefix}_jd.json"
                )

                jd_report_path = os.path.join(
                    JD_REPORT_DIR,
                    f"{prefix}_analysis.md"
                )

                job_profile_path = os.path.join(
                    JOB_PROFILE_DIR,
                    f"{prefix}_profile.json"
                )

                resume_path = os.path.join(
                    RESUME_DIR,
                    f"{prefix}_resume.md"
                )

                critic_path = os.path.join(
                    CRITIC_DIR,
                    f"{prefix}_critic.md"
                )


                save_json_file(
                    jd_json_path,
                    jd_json
                )

                save_text_file(
                    jd_report_path,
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

                save_text_file(
                    critic_path,
                    json.dumps(
                        critic,
                        ensure_ascii=False,
                        indent=2
                    )
                )


                # -----------------------------------------
                # 8. 写入投递数据库
                # -----------------------------------------

                existing_application = (
                    find_application_by_source_hash(
                        source_hash
                    )
                )


                if existing_application:

                    application = (
                        existing_application
                    )

                else:

                    application = add_application(
                        job_profile,
                        resume_path
                    )


                update_application_metadata(

                    application.get(
                        "id"
                    ),

                    {

                        "source_hash":
                            source_hash,

                        "jd_image":
                            image_path,

                        "jd_json_file":
                            jd_json_path,

                        "jd_analysis_file":
                            jd_report_path,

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

                        "version":
                            len(
                                same_jobs
                            ) + 1,

                    }

                )


                progress.progress(
                    100
                )

                status_box.success(
                    "✅ 处理完成"
                )


                st.session_state.latest_result = {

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
                        critic_score,

                    "application":
                        application,

                    "resume_path":
                        resume_path,

                    "critic_path":
                        critic_path,

                }


            except Exception as error:

                st.error(
                    f"处理失败：{error}"
                )



    # =====================================================
    # 展示最新结果
    # =====================================================

    result = st.session_state.latest_result


    if result:

        st.divider()

        jd_json = result[
            "jd_json"
        ]

        company = jd_json.get(
            "company",
            ""
        )

        position = jd_json.get(
            "position",
            ""
        )


        st.subheader(
            f"{company}｜{position}"
        )


        metric1, metric2, metric3 = st.columns(
            3
        )


        with metric1:

            st.metric(
                "Critic评分",
                (
                    f"{result['critic_score']}/100"
                    if result["critic_score"] is not None
                    else "未识别"
                )
            )


        with metric2:

            st.metric(
                "状态",
                "待投递"
            )


        with metric3:

            st.metric(
                "地点",
                jd_json.get(
                    "location",
                    "未知"
                )
            )


        result_tabs = st.tabs(
            [
                "📌 JD",
                "🧠 岗位分析",
                "📄 定制简历",
                "🔍 Critic",
            ]
        )


        with result_tabs[0]:

            st.json(
                jd_json
            )


        with result_tabs[1]:

            st.markdown(
                result[
                    "analysis_report"
                ]
            )


        with result_tabs[2]:

            st.markdown(
                result[
                    "resume"
                ]
            )

            st.download_button(
                "⬇️ 下载 Markdown 简历",
                data=result[
                    "resume"
                ],
                file_name=(
                    f"{safe_filename(company)}_"
                    f"{safe_filename(position)}"
                    "_resume.md"
                ),
                mime="text/markdown",
                use_container_width=True
            )


        with result_tabs[3]:

            st.json(
                result["critic"]
            )


            st.download_button(
                "⬇️ 下载审核报告",

                data=json.dumps(
                    result["critic"],
                    ensure_ascii=False,
                    indent=2
                ),

                file_name=(
                    f"{safe_filename(company)}_"
                    f"{safe_filename(position)}"
                    "_critic.json"
                ),

                mime="application/json",

                use_container_width=True
            )


# =========================================================
# TAB 2：投递追踪
# =========================================================

with tab_tracker:

    st.subheader(
        "📊 投递追踪"
    )

    applications = load_applications()


    # =====================================================
    # 空状态
    # =====================================================

    if not applications:

        st.info(
            "目前还没有岗位记录。"
        )


    else:

        # =================================================
        # 1. 顶部统计
        # =================================================

        total_jobs = len(
            applications
        )

        a_jobs = sum(
            1
            for item in applications
            if item.get(
                "job_rating",
                {}
            ).get(
                "grade",
                ""
            ) == "A"
        )

        applied_jobs = sum(
            1
            for item in applications
            if item.get(
                "status",
                ""
            ) in [
                "已投递",
                "笔试",
                "一面",
                "二面",
                "终面",
                "Offer"
            ]
        )

        interview_jobs = sum(
            1
            for item in applications
            if item.get(
                "status",
                ""
            ) in [
                "一面",
                "二面",
                "终面"
            ]
        )

        offer_jobs = sum(
            1
            for item in applications
            if item.get(
                "status",
                ""
            ) == "Offer"
        )


        metric_cols = st.columns(
            5
        )


        metric_cols[0].metric(
            "岗位总数",
            total_jobs
        )

        metric_cols[1].metric(
            "A档岗位",
            a_jobs
        )

        metric_cols[2].metric(
            "已投递",
            applied_jobs
        )

        metric_cols[3].metric(
            "面试中",
            interview_jobs
        )

        metric_cols[4].metric(
            "Offer",
            offer_jobs
        )


        st.divider()


        # =================================================
        # 2. 筛选
        # =================================================

        st.markdown(
            "### 🔎 岗位筛选"
        )


        filter_col1, filter_col2 = (
            st.columns(2)
        )


        with filter_col1:

            grade_filter = st.selectbox(
                "岗位评级",
                [
                    "全部",
                    "A",
                    "B",
                    "C",
                    "未评级"
                ],
                key="tracker_grade_filter"
            )


        with filter_col2:

            status_filter = st.selectbox(
                "投递状态",
                [
                    "全部",
                    "待投递",
                    "已投递",
                    "笔试",
                    "一面",
                    "二面",
                    "终面",
                    "Offer",
                    "拒绝",
                    "暂缓"
                ],
                key="tracker_status_filter"
            )


        # =================================================
        # 3. 筛选岗位
        # =================================================

        filtered_applications = []


        for item in applications:

            rating = item.get(
                "job_rating",
                {}
            )

            grade = rating.get(
                "grade",
                ""
            )

            status = item.get(
                "status",
                "待投递"
            )


            # 评级筛选

            if grade_filter != "全部":

                if grade_filter == "未评级":

                    if grade:

                        continue

                elif grade != grade_filter:

                    continue


            # 状态筛选

            if (
                status_filter != "全部"
                and
                status != status_filter
            ):

                continue


            filtered_applications.append(
                item
            )


        # =================================================
        # 4. 排序
        # =================================================

        grade_rank = {
            "A": 0,
            "B": 1,
            "C": 2,
            "": 3
        }


        filtered_applications.sort(

            key=lambda item: (

                grade_rank.get(
                    item.get(
                        "job_rating",
                        {}
                    ).get(
                        "grade",
                        ""
                    ),
                    3
                ),

                -item.get(
                    "job_rating",
                    {}
                ).get(
                    "score",
                    0
                )

            )

        )


        # =================================================
        # 5. 投递总表
        # =================================================

        st.markdown(
            "### 📋 岗位列表"
        )


        if not filtered_applications:

            st.info(
                "当前筛选条件下没有岗位。"
            )


        else:

            display_rows = []


            for item in filtered_applications:

                rating = item.get(
                    "job_rating",
                    {}
                )

                grade = rating.get(
                    "grade",
                    "-"
                )

                job_score = rating.get(
                    "score",
                    "-"
                )

                gaps = rating.get(
                    "gaps",
                    []
                )


                if isinstance(
                    gaps,
                    list
                ):

                    gaps_text = "；".join(
                        gaps[:3]
                    )

                else:

                    gaps_text = str(
                        gaps
                    )


                # 获取岗位类型

                profile = item.get(
                    "jd",
                    {}
                ).get(
                    "profile",
                    {}
                )

                role_type = profile.get(
                    "role_type",
                    []
                )


                if isinstance(
                    role_type,
                    list
                ):

                    role_type_text = " / ".join(
                        role_type
                    )

                else:

                    role_type_text = str(
                        role_type
                    )


                display_rows.append(

                    {

                        "评级":
                            grade,

                        "岗位分":
                            job_score,

                        "Critic":
                            item.get(
                                "critic_score",
                                "-"
                            ),

                        "公司":
                            item.get(
                                "company",
                                ""
                            ),

                        "岗位":
                            item.get(
                                "position",
                                ""
                            ),

                        "岗位类型":
                            role_type_text,

                        "状态":
                            item.get(
                                "status",
                                "待投递"
                            ),

                        "渠道":
                            item.get(
                                "apply_channel",
                                ""
                            ),

                        "投递日期":
                            item.get(
                                "apply_date",
                                ""
                            ),

                        "主要缺口":
                            gaps_text

                    }

                )


            st.dataframe(
                display_rows,
                width="stretch",
                hide_index=True
            )


        st.divider()


        # =================================================
        # 6. 岗位评级说明
        # =================================================

        with st.expander(
            "📌 A / B / C 评级是什么意思？"
        ):

            st.markdown(
                """
**A档｜优先投递**

岗位方向和核心能力高度匹配，已有较强项目证据，应优先投入时间进行定制和投递。

**B档｜正常投递**

整体方向匹配，但存在1-2项明显能力、行业或经历缺口，仍值得投递。

**C档｜低优先级**

岗位方向偏离当前求职目标，或存在较大的关键能力缺口，一般不作为重点岗位。
"""
            )


        st.divider()


        # =================================================
        # 7. 更新投递状态
        # =================================================

        st.subheader(
            "✏️ 更新投递记录"
        )


        options = {

            (
                f"{item.get('job_rating', {}).get('grade', '-')}"
                f"｜{item.get('company', '')}"
                f"｜{item.get('position', '')}"
                f"｜{item.get('id', '')}"
            ):
            item

            for item in applications

        }


        selected_label = st.selectbox(
            "选择岗位",
            list(
                options.keys()
            ),
            key="tracker_job_select"
        )


        selected_item = options[
            selected_label
        ]


        # =================================================
        # 8. 当前岗位信息
        # =================================================

        selected_rating = selected_item.get(
            "job_rating",
            {}
        )


        info_col1, info_col2, info_col3 = (
            st.columns(3)
        )


        info_col1.metric(
            "岗位评级",
            selected_rating.get(
                "grade",
                "-"
            )
        )


        info_col2.metric(
            "岗位匹配分",
            selected_rating.get(
                "score",
                "-"
            )
        )


        info_col3.metric(
            "简历 Critic",
            selected_item.get(
                "critic_score",
                "-"
            )
        )


        rating_reason = selected_rating.get(
            "reason",
            ""
        )


        if rating_reason:

            st.info(
                f"评级理由：{rating_reason}"
            )


        selected_gaps = selected_rating.get(
            "gaps",
            []
        )


        if selected_gaps:

            st.markdown(
                "**主要缺口：**"
            )

            for gap in selected_gaps[:3]:

                st.write(
                    f"• {gap}"
                )


        # =================================================
        # 9. 投递信息
        # =================================================

        status_options = [

            "待投递",
            "已投递",
            "笔试",
            "一面",
            "二面",
            "终面",
            "Offer",
            "拒绝",
            "暂缓"

        ]


        current_status = selected_item.get(
            "status",
            "待投递"
        )


        try:

            current_index = (
                status_options.index(
                    current_status
                )
            )

        except ValueError:

            current_index = 0


        new_status = st.selectbox(
            "投递状态",
            status_options,
            index=current_index,
            key="tracker_status_edit"
        )


        apply_col1, apply_col2 = (
            st.columns(2)
        )


        with apply_col1:

            apply_channel = st.text_input(
                "投递渠道",
                value=selected_item.get(
                    "apply_channel",
                    ""
                ),
                placeholder="例如：官网 / Boss / 实习僧 / 内推"
            )


        with apply_col2:

            apply_date = st.text_input(
                "投递日期",
                value=selected_item.get(
                    "apply_date",
                    ""
                ),
                placeholder="例如：2026-08-26"
            )


        # =================================================
        # 10. 使用的简历版本
        # =================================================

        resume_data = selected_item.get(
            "resume",
            {}
        )


        resume_versions = []


        if isinstance(
            resume_data,
            dict
        ):

            versions = resume_data.get(
                "versions",
                []
            )


            for version in versions:

                version_name = version.get(
                    "version",
                    ""
                )

                if version_name:

                    resume_versions.append(
                        version_name
                    )


        if not resume_versions:

            resume_versions = [
                "v1"
            ]


        current_resume_version = selected_item.get(
            "applied_resume_version",
            resume_versions[-1]
        )


        try:

            resume_version_index = (
                resume_versions.index(
                    current_resume_version
                )
            )

        except ValueError:

            resume_version_index = (
                len(
                    resume_versions
                ) - 1
            )


        applied_resume_version = st.selectbox(
            "本次投递使用简历版本",
            resume_versions,
            index=resume_version_index,
            key="tracker_resume_version"
        )


        # =================================================
        # 11. Notes
        # =================================================

        notes = st.text_area(
            "备注",
            value=selected_item.get(
                "notes",
                ""
            ),
            placeholder=(
                "例如：Boss已读未回 / "
                "约了周三一面 / "
                "需要补RAG相关准备"
            )
        )


        # =================================================
        # 12. 保存
        # =================================================

        if st.button(
            "💾 保存投递记录",
            width="stretch",
            key="tracker_save"
        ):

            update_application_metadata(

                selected_item.get(
                    "id"
                ),

                {

                    "status":
                        new_status,

                    "apply_channel":
                        apply_channel.strip(),

                    "apply_date":
                        apply_date.strip(),

                    "applied_resume_version":
                        applied_resume_version,

                    "notes":
                        notes,

                    "updated_time":
                        datetime.now().strftime(
                            "%Y-%m-%d %H:%M"
                        )

                }

            )


            st.success(
                "投递记录已更新。"
            )

            st.rerun()