from core.application_manager import (
    load_applications,
    update_application_metadata
)

from core.email_event_manager import (
    load_email_events,
    save_email_events,
    load_pending_updates,
    create_pending_update
)

from workflows.jd_application_pipeline import (
    process_jd_application,
    persist_jd_application
)


# =========================================================
# Tracker 支持的正式状态
# =========================================================

TRACKER_STATUSES = [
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


# =========================================================
# 根据 Email Event 判断它代表的求职阶段
# =========================================================

def resolve_event_status(
    event
):

    stage = event.get(
        "stage"
    )

    if stage in TRACKER_STATUSES:

        return stage


    event_type = event.get(
        "event_type"
    )


    event_type_status_map = {

        "written_test":
            "笔试",

        "offer":
            "Offer",

        "rejection":
            "拒绝"

    }


    return event_type_status_map.get(
        event_type
    )


# =========================================================
# 查找 Application
# =========================================================

def find_application_by_id(
    application_id
):

    applications = (
        load_applications()
    )


    return next(

        (
            item
            for item in applications

            if str(
                item.get(
                    "id"
                )
            ) == str(
                application_id
            )
        ),

        None

    )


# =========================================================
# 防止同一封邮件生成重复 Pending
# =========================================================

def pending_exists(
    email_event_id,
    field
):

    pending_updates = (
        load_pending_updates()
    )


    for pending in pending_updates:

        if (
            str(
                pending.get(
                    "email_event_id"
                )
            )
            ==
            str(
                email_event_id
            )
            and
            pending.get(
                "field"
            )
            ==
            field
            and
            pending.get(
                "status",
                "pending"
            )
            ==
            "pending"
        ):

            return True


    return False


# =========================================================
# 创建 Pending
# =========================================================

def create_pending_if_needed(
    application,
    event,
    field,
    new_value,
    reason
):

    if new_value in [
        None,
        ""
    ]:

        return None


    old_value = application.get(
        field
    )


    if str(
        old_value or ""
    ) == str(
        new_value or ""
    ):

        return None


    if pending_exists(
        event.get(
            "id"
        ),
        field
    ):

        return None


    return create_pending_update(

        application_id=
            application.get(
                "id"
            ),

        email_event_id=
            event.get(
                "id"
            ),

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
# JD + Email Event → 恢复历史岗位
# =========================================================

def recover_application_with_jd(
    email_event_id,
    image_path
):

    # -----------------------------------------------------
    # 1. 找到 Email Event
    # -----------------------------------------------------

    email_events = (
        load_email_events()
    )


    event = next(

        (
            item
            for item in email_events

            if str(
                item.get(
                    "id"
                )
            ) == str(
                email_event_id
            )
        ),

        None

    )


    if not event:

        return {
            "success":
                False,

            "message":
                "找不到对应邮件事件"
        }


    if not event.get(
        "is_job_related"
    ):

        return {
            "success":
                False,

            "message":
                "这不是招聘邮件"
        }


    if event.get(
        "application_id"
    ):

        return {
            "success":
                False,

            "message":
                "这封邮件已经关联岗位"
        }


    # -----------------------------------------------------
    # 2. 复用现有 JD Pipeline
    # -----------------------------------------------------

    pipeline_result = (
        process_jd_application(
            image_path
        )
    )


    # -----------------------------------------------------
    # 3. 保存 Pipeline 结果
    #
    # 注意：
    # 此处不直接写 status
    # 邮件状态继续走 Pending Update
    # -----------------------------------------------------

    persist_result = (
        persist_jd_application(

            image_path=
                image_path,

            result=
                pipeline_result

        )
    )


    application = (
        persist_result.get(
            "application"
        )
    )


    if not application:

        return {
            "success":
                False,

            "message":
                "JD 已分析，但岗位保存失败"
        }


    application_id = (
        application.get(
            "id"
        )
    )


    created_new = (
        persist_result.get(
            "created_new",
            False
        )
    )


    # -----------------------------------------------------
    # 4. 如果是真正新建的历史岗位
    # 才标记 source = email_recovery
    #
    # 已有岗位不覆盖原 source
    # -----------------------------------------------------

    recovery_metadata = {

        "source_email_event_id":
            event.get(
                "id"
            )

    }


    if created_new:

        recovery_metadata[
            "source"
        ] = "email_recovery"


    update_application_metadata(

        application_id,

        recovery_metadata

    )


    # -----------------------------------------------------
    # 5. Email Event 反向关联 Application
    # -----------------------------------------------------

    event[
        "application_id"
    ] = application_id


    event[
        "manual_link_source"
    ] = "jd_recovery"


    save_email_events(
        email_events
    )


    # 重新读取 Application
    application = (
        find_application_by_id(
            application_id
        )
        or
        application
    )


    # -----------------------------------------------------
    # 6. 根据邮件内容建立 Pending Updates
    # -----------------------------------------------------

    pending_created = []


    suggested_status = (
        resolve_event_status(
            event
        )
    )


    status_pending = (
        create_pending_if_needed(

            application=
                application,

            event=
                event,

            field=
                "status",

            new_value=
                suggested_status,

            reason=(
                "历史招聘邮件关联岗位后，"
                "根据邮件中的招聘阶段生成状态建议。"
            )

        )
    )


    if status_pending:

        pending_created.append(
            status_pending
        )


    # -----------------------------------------------------
    # 7. 面试时间
    # -----------------------------------------------------

    interview_time_pending = (
        create_pending_if_needed(

            application=
                application,

            event=
                event,

            field=
                "interview_time",

            new_value=
                event.get(
                    "interview_time"
                ),

            reason=
                "招聘邮件明确提供了面试时间。"

        )
    )


    if interview_time_pending:

        pending_created.append(
            interview_time_pending
        )


    # -----------------------------------------------------
    # 8. Deadline
    # -----------------------------------------------------

    deadline_pending = (
        create_pending_if_needed(

            application=
                application,

            event=
                event,

            field=
                "deadline",

            new_value=
                event.get(
                    "deadline"
                ),

            reason=
                "招聘邮件明确提供了截止时间。"

        )
    )


    if deadline_pending:

        pending_created.append(
            deadline_pending
        )


    return {

        "success":
            True,

        "message":
            (
                "已创建并关联岗位"
                if created_new
                else
                "已找到已有岗位并完成关联"
            ),

        "created_new":
            created_new,

        "application":
            application,

        "email_event":
            event,

        "pipeline_result":
            pipeline_result,

        "pending_updates":
            pending_created

    }