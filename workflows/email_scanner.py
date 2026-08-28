from datetime import datetime, timedelta

from core.email_reader import (
    fetch_recent_email_headers,
    fetch_email_by_uid
)

from core.email_event_manager import (
    find_email_event_by_message_id
)

from workflows.email_pipeline import (
    process_email
)


DEFAULT_ACCOUNTS = [
    "qq",
    "163"
]


# =========================================================
# 时间解析
# =========================================================

def parse_received_time(
    value
):

    if not value:
        return None

    try:

        return datetime.strptime(
            value,
            "%Y-%m-%d %H:%M:%S"
        )

    except Exception:

        return None


# =========================================================
# 邮件唯一 ID
# =========================================================

def get_email_identity(
    account_name,
    email_data
):

    message_id = (
        email_data.get(
            "message_id",
            ""
        )
        or ""
    ).strip()


    if message_id:
        return message_id


    # 极少数邮件没有 Message-ID
    # 此时使用 account + UID 做本地兜底
    uid = email_data.get(
        "uid",
        ""
    )

    return (
        f"<local:{account_name}:{uid}>"
    )


# =========================================================
# 扫描一个邮箱
# =========================================================

def scan_email_account(
    account_name,
    days_back=2,
    header_limit=50
):

    result = {

        "account":
            account_name,

        "scanned_headers":
            0,

        "within_window":
            0,

        "already_processed":
            0,

        "processed":
            0,

        "job_related":
            0,

        "pending_updates":
            0,

        "errors":
            [],

        "items":
            []

    }


    # =====================================================
    # 1. 获取最近邮件头
    # =====================================================

    headers = fetch_recent_email_headers(
        account_name=
            account_name,

        limit=
            header_limit,

        unread_only=
            False
    )


    result[
        "scanned_headers"
    ] = len(
        headers
    )


    cutoff = (
        datetime.now()
        -
        timedelta(
            days=days_back
        )
    )


    candidates = []


    # =====================================================
    # 2. 时间过滤 + 去重
    # =====================================================

    for header in headers:

        received_time = (
            parse_received_time(
                header.get(
                    "received_at"
                )
            )
        )


        if (
            received_time
            and
            received_time < cutoff
        ):

            continue


        result[
            "within_window"
        ] += 1


        message_id = (
            get_email_identity(
                account_name,
                header
            )
        )


        existing = (
            find_email_event_by_message_id(
                message_id
            )
        )


        if existing:

            result[
                "already_processed"
            ] += 1

            continue


        header[
            "_received_datetime"
        ] = received_time


        candidates.append(
            header
        )


    # =====================================================
    # 3. 必须旧 → 新处理
    # =====================================================

    candidates.sort(
        key=lambda item: (
            item.get(
                "_received_datetime"
            )
            or
            datetime.min
        )
    )


    # =====================================================
    # 4. 逐封处理
    # =====================================================

    for header in candidates:

        uid = header.get(
            "uid"
        )


        try:

            email_data = (
                fetch_email_by_uid(
                    account_name=
                        account_name,

                    uid=
                        uid
                )
            )


            if not email_data:

                raise RuntimeError(
                    "完整邮件读取失败"
                )


            # 没有 Message-ID 时使用本地兜底 ID
            if not email_data.get(
                "message_id"
            ):

                email_data[
                    "message_id"
                ] = get_email_identity(
                    account_name,
                    header
                )


            pipeline_result = (
                process_email(
                    email_data
                )
            )


            status = (
                pipeline_result.get(
                    "status"
                )
            )


            if (
                status
                ==
                "already_processed"
            ):

                result[
                    "already_processed"
                ] += 1

                continue


            result[
                "processed"
            ] += 1


            analysis = (
                pipeline_result.get(
                    "analysis"
                )
                or {}
            )


            pending_updates = (
                pipeline_result.get(
                    "pending_updates"
                )
                or []
            )


            if analysis.get(
                "is_job_related"
            ):

                result[
                    "job_related"
                ] += 1


            result[
                "pending_updates"
            ] += len(
                pending_updates
            )


            result[
                "items"
            ].append(
                {

                    "subject":
                        email_data.get(
                            "subject"
                        ),

                    "received_at":
                        email_data.get(
                            "received_at"
                        ),

                    "category":
                        analysis.get(
                            "category"
                        ),

                    "is_job_related":
                        analysis.get(
                            "is_job_related",
                            False
                        ),

                    "company":
                        analysis.get(
                            "company"
                        ),

                    "position":
                        analysis.get(
                            "position"
                        ),

                    "event_type":
                        analysis.get(
                            "event_type"
                        ),

                    "summary":
                        analysis.get(
                            "summary"
                        ),

                    "pending_count":
                        len(
                            pending_updates
                        )

                }
            )


        except Exception as error:

            result[
                "errors"
            ].append(
                {

                    "uid":
                        uid,

                    "subject":
                        header.get(
                            "subject"
                        ),

                    "error":
                        str(
                            error
                        )

                }
            )


    return result


# =========================================================
# 扫描全部邮箱
# =========================================================

def scan_all_email_accounts(
    days_back=2,
    header_limit=50
):

    results = []


    for account_name in (
        DEFAULT_ACCOUNTS
    ):

        try:

            account_result = (
                scan_email_account(
                    account_name=
                        account_name,

                    days_back=
                        days_back,

                    header_limit=
                        header_limit
                )
            )


        except Exception as error:

            account_result = {

                "account":
                    account_name,

                "scanned_headers":
                    0,

                "within_window":
                    0,

                "already_processed":
                    0,

                "processed":
                    0,

                "job_related":
                    0,

                "pending_updates":
                    0,

                "errors": [
                    {
                        "error":
                            str(
                                error
                            )
                    }
                ],

                "items":
                    []

            }


        results.append(
            account_result
        )


    return results