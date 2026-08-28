import re

from core.email_event_manager import (
    load_email_events
)


INTERVIEW_STAGES = [
    "一面",
    "二面",
    "终面"
]


# =========================================================
# 从邮件原文判断是否明确写了面试轮次
# =========================================================

def detect_explicit_stage(
    email_data
):

    subject = email_data.get(
        "subject",
        ""
    )

    body = email_data.get(
        "body",
        ""
    )

    full_text = (
        f"{subject}\n{body}"
    )


    patterns = {

        "一面": [
            r"第一轮面试",
            r"第一轮",
            r"一面",
            r"初面",
            r"first[\s-]?round",
            r"1st[\s-]?round"
        ],

        "二面": [
            r"第二轮面试",
            r"第二轮",
            r"二面",
            r"复面",
            r"second[\s-]?round",
            r"2nd[\s-]?round"
        ],

        "终面": [
            r"终面",
            r"最终面试",
            r"最终轮面试",
            r"final[\s-]?round",
            r"final interview"
        ]

    }


    for stage, stage_patterns in (
        patterns.items()
    ):

        for pattern in stage_patterns:

            if re.search(
                pattern,
                full_text,
                re.I
            ):

                return stage


    return None


# =========================================================
# 获取岗位已有邮件事件
# =========================================================

def get_application_email_events(
    application_id
):

    events = load_email_events()

    return [
        event
        for event in events
        if str(
            event.get(
                "application_id"
            )
        ) == str(
            application_id
        )
    ]


# =========================================================
# 阶段解析
# =========================================================

def resolve_stage(
    email_data,
    email_analysis,
    application
):

    current_status = application.get(
        "status",
        "待投递"
    )

    event_type = email_analysis.get(
        "event_type"
    )

    application_id = application.get(
        "id"
    )


    result = {

        "current_stage":
            current_status,

        "suggested_stage":
            None,

        "stage_source":
            None,

        "stage_confidence":
            0.0,

        "stage_reason":
            "",

        "should_update_status":
            False

    }


    # =====================================================
    # 1. 邮件明确写了轮次
    # =====================================================

    explicit_stage = detect_explicit_stage(
        email_data
    )


    if explicit_stage:

        result.update(
            {

                "suggested_stage":
                    explicit_stage,

                "stage_source":
                    "explicit",

                "stage_confidence":
                    1.0,

                "stage_reason":
                    (
                        "邮件正文明确出现"
                        f"「{explicit_stage}」相关表述。"
                    ),

                "should_update_status":
                    (
                        current_status
                        != explicit_stage
                    )

            }
        )

        return result


    # =====================================================
    # 2. 非面试类邮件
    # =====================================================

    if event_type not in [
        "interview_invitation",
        "interview_change",
        "interview_reminder"
    ]:

        parsed_stage = email_analysis.get(
            "stage"
        )


        if parsed_stage in [
            "笔试",
            "Offer",
            "拒绝"
        ]:

            result.update(
                {

                    "suggested_stage":
                        parsed_stage,

                    "stage_source":
                        "email_analysis",

                    "stage_confidence":
                        0.95,

                    "stage_reason":
                        (
                            "邮件内容明确对应"
                            f"{parsed_stage}阶段。"
                        ),

                    "should_update_status":
                        (
                            current_status
                            != parsed_stage
                        )

                }
            )


        return result


    # =====================================================
    # 3. 面试提醒 / 时间变化
    # 不推进轮次
    # =====================================================

    if event_type in [
        "interview_change",
        "interview_reminder"
    ]:

        if current_status in (
            INTERVIEW_STAGES
        ):

            result.update(
                {

                    "suggested_stage":
                        current_status,

                    "stage_source":
                        "current_application",

                    "stage_confidence":
                        0.95,

                    "stage_reason":
                        (
                            "该邮件属于面试提醒或时间变更，"
                            "不应自动推进面试轮次。"
                        ),

                    "should_update_status":
                        False

                }
            )


        return result


    # =====================================================
    # 4. 新的面试邀请
    # =====================================================

    previous_events = (
        get_application_email_events(
            application_id
        )
    )


    previous_interviews = [

        event
        for event in previous_events

        if event.get(
            "event_type"
        ) == "interview_invitation"

    ]


    # -----------------------------------------------------
    # 当前还没有进入面试
    # → 首次面试邀请，大概率一面
    # -----------------------------------------------------

    if current_status in [
        "待投递",
        "已投递",
        "简历筛选",
        "笔试"
    ]:

        if not previous_interviews:

            result.update(
                {

                    "suggested_stage":
                        "一面",

                    "stage_source":
                        "inferred",

                    "stage_confidence":
                        0.85,

                    "stage_reason":
                        (
                            "邮件为面试邀请，"
                            "当前岗位尚未进入面试阶段，"
                            "且没有历史面试邀请记录，"
                            "因此推测为一面。"
                        ),

                    "should_update_status":
                        True

                }
            )

            return result


    # -----------------------------------------------------
    # 当前已经是一面
    # 又收到新的面试邀请
    # → 大概率二面
    # -----------------------------------------------------

    if current_status == "一面":

        result.update(
            {

                "suggested_stage":
                    "二面",

                "stage_source":
                    "inferred",

                "stage_confidence":
                    0.75,

                "stage_reason":
                    (
                        "岗位当前状态为一面，"
                        "又收到新的面试邀请，"
                        "因此推测进入二面。"
                    ),

                "should_update_status":
                    True

            }
        )

        return result


    # -----------------------------------------------------
    # 当前已经二面
    # 再收到新的面试邀请
    # → 可能是终面，但置信度降低
    # -----------------------------------------------------

    if current_status == "二面":

        result.update(
            {

                "suggested_stage":
                    "终面",

                "stage_source":
                    "inferred",

                "stage_confidence":
                    0.60,

                "stage_reason":
                    (
                        "岗位当前状态为二面，"
                        "又收到新的面试邀请。"
                        "可能进入下一轮或终面，"
                        "需要人工确认。"
                    ),

                "should_update_status":
                    True

            }
        )

        return result


    return result