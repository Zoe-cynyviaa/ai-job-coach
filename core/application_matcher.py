import re
from difflib import SequenceMatcher

from core.application_manager import load_applications


# =========================================================
# 文本标准化
# =========================================================

def normalize_text(text):

    if not text:
        return ""

    text = str(text).lower().strip()

    text = re.sub(
        r"[\s\-_/|·（）()【】\[\]，,。.]+",
        "",
        text
    )

    return text


def normalize_company(text):

    text = normalize_text(
        text
    )

    # 只去除典型工商后缀，
    # 不删除“影石”“字节跳动”等真正有识别度的内容
    suffixes = [
        "股份有限公司",
        "有限责任公司",
        "有限公司"
    ]

    for suffix in suffixes:

        if text.endswith(
            suffix
        ):

            text = text[
                :-len(suffix)
            ]

            break

    return text


# =========================================================
# 相似度
# =========================================================

def text_similarity(
    left,
    right
):

    left = normalize_text(
        left
    )

    right = normalize_text(
        right
    )

    if not left or not right:
        return 0.0

    if left == right:
        return 1.0

    # 一个名称完整包含另一个，通常说明高度相关
    if (
        left in right
        or
        right in left
    ):
        return 0.92

    return SequenceMatcher(
        None,
        left,
        right
    ).ratio()


def company_similarity(
    email_company,
    application_company
):

    left = normalize_company(
        email_company
    )

    right = normalize_company(
        application_company
    )

    if not left or not right:
        return 0.0

    if left == right:
        return 1.0

    if (
        left in right
        or
        right in left
    ):
        return 0.95


    # 对中文公司名，
    # 如果存在长度>=2的明显公共片段，也给予一定分数
    common_bonus = 0.0

    for length in range(
        min(
            len(left),
            len(right),
            6
        ),
        1,
        -1
    ):

        found = False

        for start in range(
            len(left) - length + 1
        ):

            fragment = left[
                start:start + length
            ]

            if fragment in right:

                if length >= 4:
                    common_bonus = 0.88

                elif length == 3:
                    common_bonus = 0.80

                elif length == 2:
                    common_bonus = 0.70

                found = True
                break

        if found:
            break


    sequence_score = SequenceMatcher(
        None,
        left,
        right
    ).ratio()


    return max(
        common_bonus,
        sequence_score
    )


# =========================================================
# 单岗位评分
# =========================================================

def score_application_match(
    email_data,
    application
):

    email_company = email_data.get(
        "company"
    )

    email_position = email_data.get(
        "position"
    )

    application_company = application.get(
        "company",
        ""
    )

    application_position = application.get(
        "position",
        ""
    )


    company_score = company_similarity(
        email_company,
        application_company
    )


    position_score = text_similarity(
        email_position,
        application_position
    )


    # 岗位名称比公司工商全称变化更少，
    # 因此岗位权重略高
    total_score = (
        company_score * 0.45
        +
        position_score * 0.55
    )


    # 已拒绝 / 暂缓岗位略微降低优先级，
    # 但不直接排除，因为仍可能收到后续邮件
    status = application.get(
        "status",
        ""
    )

    if status in [
        "拒绝",
        "暂缓"
    ]:

        total_score -= 0.05


    total_score = max(
        0.0,
        min(
            total_score,
            1.0
        )
    )


    return {

        "application_id":
            application.get(
                "id"
            ),

        "company":
            application_company,

        "position":
            application_position,

        "status":
            status,

        "company_score":
            round(
                company_score,
                3
            ),

        "position_score":
            round(
                position_score,
                3
            ),

        "score":
            round(
                total_score,
                3
            )

    }


# =========================================================
# 匹配岗位
# =========================================================

def match_application(
    email_analysis,
    applications=None
):

    if not email_analysis.get(
        "is_job_related"
    ):

        return {
            "matched": False,
            "reason": "不是招聘邮件",
            "match": None,
            "alternatives": []
        }


    if applications is None:

        applications = (
            load_applications()
        )


    if not applications:

        return {
            "matched": False,
            "reason": "岗位库为空",
            "match": None,
            "alternatives": []
        }


    scored = []


    for application in applications:

        result = score_application_match(
            email_analysis,
            application
        )

        scored.append(
            result
        )


    scored.sort(
        key=lambda item:
        item["score"],
        reverse=True
    )


    best = scored[0]


    alternatives = scored[
        1:4
    ]


    # >= 0.78 才自动建立关联
    if best[
        "score"
    ] >= 0.78:

        return {
            "matched": True,
            "reason": "高置信度匹配",
            "match": best,
            "alternatives": alternatives
        }


    # 0.62 - 0.78：
    # 找到了可能岗位，但需要人工确认
    if best[
        "score"
    ] >= 0.62:

        return {
            "matched": False,
            "reason": "存在候选岗位，需要人工确认",
            "match": best,
            "alternatives": alternatives
        }


    return {
        "matched": False,
        "reason": "未找到可靠对应岗位",
        "match": best,
        "alternatives": alternatives
    }