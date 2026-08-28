import os
import json
import uuid
from datetime import datetime

from core.application_manager import (
    load_applications,
    update_application_metadata,
)


BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

EMAIL_EVENTS_FILE = os.path.join(
    BASE_DIR,
    "database",
    "email_events.json"
)

PENDING_UPDATES_FILE = os.path.join(
    BASE_DIR,
    "database",
    "pending_updates.json"
)


# =========================
# 基础 JSON 读写
# =========================

def _load_json_list(file_path):

    if not os.path.exists(file_path):
        return []

    try:
        with open(
            file_path,
            "r",
            encoding="utf-8"
        ) as f:

            data = json.load(f)

            if isinstance(data, list):
                return data

            return []

    except (
        json.JSONDecodeError,
        OSError
    ):
        return []


def _save_json_list(
    file_path,
    data
):

    os.makedirs(
        os.path.dirname(file_path),
        exist_ok=True
    )

    with open(
        file_path,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            ensure_ascii=False,
            indent=2
        )


# =========================
# Email Events
# =========================

def load_email_events():
    return _load_json_list(
        EMAIL_EVENTS_FILE
    )


def save_email_events(events):
    _save_json_list(
        EMAIL_EVENTS_FILE,
        events
    )


def find_email_event_by_message_id(
    message_id
):

    if not message_id:
        return None

    events = load_email_events()

    for event in events:

        if event.get(
            "message_id"
        ) == message_id:

            return event

    return None


def add_email_event(
    message_id,
    account,
    sender,
    subject,
    received_at,
    application_id=None,
    event_type=None,
    company=None,
    position=None,
    stage=None,
    event_time=None,
    interview_time=None,
    deadline=None,
    summary=None,
    raw_text=None,

    # 新增字段
    category=None,
    is_job_related=False,
    action_required=False,
    next_action=None,
    confidence=None,
    uid=None,

    stage_source=None,
    stage_confidence=None,
    stage_reason=None,

    match_score=None
):

    # =====================================================
    # Message-ID 去重
    # =====================================================

    existing = (
        find_email_event_by_message_id(
            message_id
        )
    )

    if existing:
        return existing


    events = load_email_events()


    event = {

        "id":
            uuid.uuid4().hex,

        "message_id":
            message_id,

        "account":
            account,

        "uid":
            uid,

        "sender":
            sender,

        "subject":
            subject,

        "received_at":
            received_at,


        # =========================
        # 邮件分类
        # =========================

        "category":
            category,

        "is_job_related":
            is_job_related,

        "action_required":
            action_required,

        "next_action":
            next_action,

        "confidence":
            confidence,


        # =========================
        # 求职关联
        # =========================

        "application_id":
            application_id,

        "company":
            company,

        "position":
            position,

        "match_score":
            match_score,


        # =========================
        # 招聘事件
        # =========================

        "event_type":
            event_type,

        "stage":
            stage,

        "stage_source":
            stage_source,

        "stage_confidence":
            stage_confidence,

        "stage_reason":
            stage_reason,

        "event_time":
            event_time,

        "interview_time":
            interview_time,

        "deadline":
            deadline,

        "summary":
            summary,


        # 暂时默认不建议保存完整正文
        # pipeline 后面会传 None
        "raw_text":
            raw_text,


        "created_at":
            datetime.now().isoformat(
                timespec="seconds"
            )

    }


    events.append(
        event
    )


    save_email_events(
        events
    )


    return event


# =========================
# Pending Updates
# =========================

def load_pending_updates():
    return _load_json_list(
        PENDING_UPDATES_FILE
    )


def save_pending_updates(updates):
    _save_json_list(
        PENDING_UPDATES_FILE,
        updates
    )


def create_pending_update(
    application_id,
    email_event_id,
    field,
    old_value,
    new_value,
    reason
):

    updates = load_pending_updates()

    pending = {

        "id":
        uuid.uuid4().hex,

        "application_id":
        str(application_id),

        "email_event_id":
        email_event_id,

        "field":
        field,

        "old_value":
        old_value,

        "new_value":
        new_value,

        "reason":
        reason,

        "status":
        "pending",

        "created_at":
        datetime.now().isoformat(
            timespec="seconds"
        ),

        "reviewed_at":
        None

    }

    updates.append(
        pending
    )

    save_pending_updates(
        updates
    )

    return pending


def get_pending_updates():

    updates = load_pending_updates()

    return [
        item
        for item in updates
        if item.get("status") == "pending"
    ]


# =========================
# 人工确认
# =========================

def approve_pending_update(
    pending_id
):

    updates = load_pending_updates()

    target = None

    for item in updates:

        if item.get(
            "id"
        ) == pending_id:

            target = item
            break

    if not target:
        return {
            "success": False,
            "message": "找不到这条 Pending Update"
        }

    if target.get(
        "status"
    ) != "pending":

        return {
            "success": False,
            "message": "这条更新已经处理过"
        }

    application_id = target.get(
        "application_id"
    )

    field = target.get(
        "field"
    )

    new_value = target.get(
        "new_value"
    )

    applications = load_applications()

    application = None

    for item in applications:

        if str(
            item.get("id")
        ) == str(
            application_id
        ):

            application = item
            break

    if not application:

        return {
            "success": False,
            "message": "找不到关联岗位"
        }

    # 保留原有 timeline 内容
    timeline = application.get(
        "timeline",
        {}
    )

    timeline["updated"] = (
        datetime.now().strftime(
            "%Y-%m-%d"
        )
    )

    update_application_metadata(
        application_id,
        {
            field: new_value,
            "timeline": timeline
        }
    )

    target["status"] = "approved"

    target["reviewed_at"] = (
        datetime.now().isoformat(
            timespec="seconds"
        )
    )

    save_pending_updates(
        updates
    )

    return {
        "success": True,
        "message": "岗位信息已更新"
    }


def reject_pending_update(
    pending_id
):

    updates = load_pending_updates()

    for item in updates:

        if item.get(
            "id"
        ) == pending_id:

            item["status"] = "rejected"

            item["reviewed_at"] = (
                datetime.now().isoformat(
                    timespec="seconds"
                )
            )

            save_pending_updates(
                updates
            )

            return {
                "success": True,
                "message": "已忽略本次更新"
            }

    return {
        "success": False,
        "message": "找不到这条 Pending Update"
    }