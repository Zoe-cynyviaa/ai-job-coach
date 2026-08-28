import os
import json
import re

from core.llm import llm


BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)


PROMPT_FILE = os.path.join(
    BASE_DIR,
    "prompts",
    "email_analysis_prompt.md"
)


# =========================================================
# 加载 Prompt
# =========================================================

def load_email_analysis_prompt():

    with open(
        PROMPT_FILE,
        "r",
        encoding="utf-8"
    ) as f:

        return f.read()


# =========================================================
# 提取 JSON
# =========================================================

def extract_json_result(
    text
):

    if not text:

        return None


    text = text.strip()


    # 直接 JSON
    try:

        return json.loads(
            text
        )

    except Exception:

        pass


    # ```json ... ```
    match = re.search(
        r"```json\s*(\{.*\})\s*```",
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


    # ``` ... ```
    match = re.search(
        r"```\s*(\{.*\})\s*```",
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


    # 尝试寻找 JSON 对象
    start = text.find(
        "{"
    )

    end = text.rfind(
        "}"
    )


    if (
        start != -1
        and
        end != -1
        and
        end > start
    ):

        candidate = text[
            start:end + 1
        ]

        try:

            return json.loads(
                candidate
            )

        except Exception:

            pass


    return None


# =========================================================
# 基础结果
# =========================================================

def empty_result():

    return {

        "category":
            "other",

        "is_job_related":
            False,

        "company":
            None,

        "position":
            None,

        "event_type":
            None,

        "stage":
            None,

        "event_time":
            None,

        "interview_time":
            None,

        "deadline":
            None,

        "action_required":
            False,

        "next_action":
            None,

        "summary":
            "",

        "confidence":
            0.0

    }


# =========================================================
# 清洗 / 校验
# =========================================================

def normalize_result(
    result
):

    normalized = empty_result()


    if not isinstance(
        result,
        dict
    ):

        return normalized


    normalized.update(
        {
            key: result.get(
                key,
                default_value
            )
            for key, default_value
            in normalized.items()
        }
    )


    allowed_categories = {

        "job_recruitment",
        "academic",
        "finance",
        "account_notice",
        "newsletter",
        "promotion",
        "other"

    }


    if (
        normalized["category"]
        not in allowed_categories
    ):

        normalized[
            "category"
        ] = "other"


    normalized[
        "is_job_related"
    ] = (
        normalized["category"]
        == "job_recruitment"
    )


    # 非招聘邮件禁止保留招聘字段
    if not normalized[
        "is_job_related"
    ]:

        normalized[
            "company"
        ] = None

        normalized[
            "position"
        ] = None

        normalized[
            "event_type"
        ] = None

        normalized[
            "stage"
        ] = None

        normalized[
            "event_time"
        ] = None

        normalized[
            "interview_time"
        ] = None

        normalized[
            "deadline"
        ] = None

        normalized[
            "action_required"
        ] = False

        normalized[
            "next_action"
        ] = None


    # confidence 限制在 0-1
    try:

        confidence = float(
            normalized.get(
                "confidence",
                0
            )
        )

        normalized[
            "confidence"
        ] = max(
            0.0,
            min(
                confidence,
                1.0
            )
        )

    except Exception:

        normalized[
            "confidence"
        ] = 0.0


    return normalized


# =========================================================
# AI 分析邮件
# =========================================================

def analyze_email(
    email_data
):

    system_prompt = (
        load_email_analysis_prompt()
    )


    sender = email_data.get(
        "sender",
        ""
    )

    subject = email_data.get(
        "subject",
        ""
    )

    received_at = email_data.get(
        "received_at",
        ""
    )

    body = email_data.get(
        "body",
        ""
    )


    # 防止特别长的营销邮件把 Token 撑爆
    if len(body) > 12000:

        body = body[:12000]


    prompt = f"""
{system_prompt}

---

# 待分析邮件

发件人：

{sender}

邮件标题：

{subject}

邮件收到时间：

{received_at}

邮件正文：

{body}

---

请严格按照规定输出 JSON。
"""


    response = llm.invoke(
        prompt
    )


    result = extract_json_result(
        response.content
    )


    if not result:

        fallback = empty_result()

        fallback[
            "summary"
        ] = "AI邮件解析失败"

        return fallback


    return normalize_result(
        result
    )