from core.application_manager import (
    load_applications
)

from core.email_event_manager import (
    add_email_event,
    find_email_event_by_message_id,
    create_pending_update,
    load_pending_updates
)

from core.email_parser import (
    analyze_email
)

from core.application_matcher import (
    match_application
)

from core.stage_resolver import (
    resolve_stage
)


# =========================================================
# 查找 Application
# =========================================================

def find_application_by_id(
    application_id
):

    applications = load_applications()

    for application in applications:

        if str(
            application.get(
                "id"
            )
        ) == str(
            application_id
        ):

            return application

    return None


# =========================================================
# 防止重复 Pending Update
# =========================================================

def find_existing_pending_update(
    email_event_id,
    field
):

    updates = load_pending_updates()

    for item in updates:

        if (
            str(
                item.get(
                    "email_event_id"
                )
            )
            ==
            str(
                email_event_id
            )
            and
            item.get(
                "field"
            ) == field
        ):

            return item

    return None


# =========================================================
# 创建 Pending Update（带去重）
# =========================================================

def create_pending_if_needed(
    application_id,
    email_event_id,
    field,
    old_value,
    new_value,
    reason
):

    if new_value is None:
        return None


    if str(
        old_value or ""
    ) == str(
        new_value or ""
    ):

        return None


    existing = find_existing_pending_update(
        email_event_id,
        field
    )


    if existing:

        return existing


    return create_pending_update(
        application_id=
            application_id,

        email_event_id=
            email_event_id,

        field=
            field,

        old_value=
            old_value,

        new_value=
            new_value,

        reason=
            reason
    )


# =========================================================
# 处理一封邮件
# =========================================================

def process_email(
    email_data
):

    message_id = email_data.get(
        "message_id",
        ""
    )


    # =====================================================
    # 1. Message-ID 去重
    # =====================================================

    if message_id:

        existing_event = (
            find_email_event_by_message_id(
                message_id
            )
        )


        if existing_event:

            return {

                "status":
                    "already_processed",

                "message":
                    "该邮件已经处理过",

                "event":
                    existing_event,

                "analysis":
                    None,

                "match":
                    None,

                "stage":
                    None,

                "pending_updates":
                    []

            }


    # =====================================================
    # 2. AI 分析邮件
    # =====================================================

    analysis = analyze_email(
        email_data
    )


    match_result = None

    matched_application = None

    stage_result = None


    # =====================================================
    # 3. 如果是招聘邮件 → 匹配岗位
    # =====================================================

    if analysis.get(
        "is_job_related"
    ):

        match_result = (
            match_application(
                analysis
            )
        )


        if match_result.get(
            "matched"
        ):

            application_id = (
                match_result.get(
                    "match",
                    {}
                ).get(
                    "application_id"
                )
            )


            matched_application = (
                find_application_by_id(
                    application_id
                )
            )


    # =====================================================
    # 4. 判断招聘阶段
    # =====================================================

    if matched_application:

        stage_result = (
            resolve_stage(
                email_data=
                    email_data,

                email_analysis=
                    analysis,

                application=
                    matched_application
            )
        )


    # =====================================================
    # 5. 决定事件里的 stage
    # =====================================================

    resolved_stage = (
        analysis.get(
            "stage"
        )
    )


    if (
        stage_result
        and
        stage_result.get(
            "suggested_stage"
        )
    ):

        resolved_stage = (
            stage_result.get(
                "suggested_stage"
            )
        )


    # =====================================================
    # 6. Application Match 数据
    # =====================================================

    application_id = None
    match_score = None


    if (
        match_result
        and
        match_result.get(
            "matched"
        )
    ):

        application_id = (
            match_result[
                "match"
            ].get(
                "application_id"
            )
        )

        match_score = (
            match_result[
                "match"
            ].get(
                "score"
            )
        )


    # =====================================================
    # 7. Stage Resolver 数据
    # =====================================================

    stage_source = None
    stage_confidence = None
    stage_reason = None


    if stage_result:

        stage_source = (
            stage_result.get(
                "stage_source"
            )
        )

        stage_confidence = (
            stage_result.get(
                "stage_confidence"
            )
        )

        stage_reason = (
            stage_result.get(
                "stage_reason"
            )
        )


    # =====================================================
    # 8. 保存 Email Event
    # =====================================================

    event = add_email_event(

        message_id=
            message_id,

        account=
            email_data.get(
                "account"
            ),

        sender=
            email_data.get(
                "sender"
            ),

        subject=
            email_data.get(
                "subject"
            ),

        received_at=
            email_data.get(
                "received_at"
            ),

        uid=
            email_data.get(
                "uid"
            ),


        category=
            analysis.get(
                "category"
            ),

        is_job_related=
            analysis.get(
                "is_job_related",
                False
            ),

        action_required=
            analysis.get(
                "action_required",
                False
            ),

        next_action=
            analysis.get(
                "next_action"
            ),

        confidence=
            analysis.get(
                "confidence"
            ),


        application_id=
            application_id,

        company=
            analysis.get(
                "company"
            ),

        position=
            analysis.get(
                "position"
            ),

        match_score=
            match_score,


        event_type=
            analysis.get(
                "event_type"
            ),

        stage=
            resolved_stage,

        stage_source=
            stage_source,

        stage_confidence=
            stage_confidence,

        stage_reason=
            stage_reason,

        event_time=
            analysis.get(
                "event_time"
            ),

        interview_time=
            analysis.get(
                "interview_time"
            ),

        deadline=
            analysis.get(
                "deadline"
            ),

        summary=
            analysis.get(
                "summary"
            ),

        # 默认不保存完整正文
        raw_text=None

    )


    # =====================================================
    # 9. 创建 Pending Updates
    # =====================================================

    pending_updates = []


    if matched_application:

        # -----------------------------------------
        # A. 岗位状态
        # -----------------------------------------

        if (
            stage_result
            and
            stage_result.get(
                "should_update_status"
            )
            and
            stage_result.get(
                "suggested_stage"
            )
        ):

            stage_pending = (
                create_pending_if_needed(

                    application_id=
                        application_id,

                    email_event_id=
                        event.get(
                            "id"
                        ),

                    field=
                        "status",

                    old_value=
                        matched_application.get(
                            "status"
                        ),

                    new_value=
                        stage_result.get(
                            "suggested_stage"
                        ),

                    reason=(
                        stage_result.get(
                            "stage_reason",
                            ""
                        )
                        +
                        (
                            " "
                            f"置信度："
                            f"{int(stage_result.get('stage_confidence', 0) * 100)}%"
                        )
                    )
                )
            )


            if stage_pending:

                pending_updates.append(
                    stage_pending
                )
        
        # -----------------------------------------
        # B. 下一招聘节点
        # -----------------------------------------

        event_time = (
            analysis.get(
                "event_time"
            )
        )

        event_type = (
            analysis.get(
                "event_type"
            )
        )


        # 只有邮件明确给出了事件时间，
        # 才创建下一节点相关 Pending Update
        if event_time:

            # 下一节点类型
            if event_type:

                event_type_pending = (
                    create_pending_if_needed(

                        application_id=
                            application_id,

                        email_event_id=
                            event.get(
                                "id"
                            ),

                        field=
                            "next_event_type",

                        old_value=
                            matched_application.get(
                                "next_event_type"
                            ),

                        new_value=
                            event_type,

                        reason=(
                            "招聘邮件中识别到"
                            f"下一招聘节点：{event_type}"
                        )
                    )
                )


                if event_type_pending:

                    pending_updates.append(
                        event_type_pending
                    )


            # 下一节点时间
            event_time_pending = (
                create_pending_if_needed(

                    application_id=
                        application_id,

                    email_event_id=
                        event.get(
                            "id"
                        ),

                    field=
                        "next_event_time",

                    old_value=
                        matched_application.get(
                            "next_event_time"
                        ),

                    new_value=
                        event_time,

                    reason=(
                        "招聘邮件中明确识别到"
                        f"招聘事件时间：{event_time}"
                    )
                )
            )


            if event_time_pending:

                pending_updates.append(
                    event_time_pending
                )

        # -----------------------------------------
        # C. 兼容旧版面试时间
        # -----------------------------------------

        interview_time = (
            analysis.get(
                "interview_time"
            )
        )


        if interview_time and not event_time:

            time_pending = (
                create_pending_if_needed(

                    application_id=
                        application_id,

                    email_event_id=
                        event.get(
                            "id"
                        ),

                    field=
                        "interview_time",

                    old_value=
                        matched_application.get(
                            "interview_time"
                        ),

                    new_value=
                        interview_time,

                    reason=(
                        "招聘邮件中明确识别到"
                        f"面试时间：{interview_time}"
                    )
                )
            )


            if time_pending:

                pending_updates.append(
                    time_pending
                )


    # =====================================================
    # 10. 返回处理结果
    # =====================================================

    return {

        "status":
            "processed",

        "message":
            "邮件处理完成",

        "event":
            event,

        "analysis":
            analysis,

        "match":
            match_result,

        "stage":
            stage_result,

        "pending_updates":
            pending_updates

    }