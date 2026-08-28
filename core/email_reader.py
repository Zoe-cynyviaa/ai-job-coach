import os
import imaplib
import email

from email.header import decode_header
from email.utils import parsedate_to_datetime

from dotenv import load_dotenv


# =========================================================
# 环境变量
# =========================================================

CORE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

ENV_PATH = os.path.join(
    CORE_DIR,
    ".env"
)

load_dotenv(
    ENV_PATH
)


# =========================================================
# 邮箱配置
# =========================================================

EMAIL_ACCOUNTS = {

    "qq": {
        "email":
            os.getenv(
                "QQ_EMAIL",
                ""
            ),

        "auth_code":
            os.getenv(
                "QQ_EMAIL_AUTH_CODE",
                ""
            ),

        "imap_host":
            "imap.qq.com",

        "imap_port":
            993
    },

    "163": {
        "email":
            os.getenv(
                "NETEASE_EMAIL",
                ""
            ),

        "auth_code":
            os.getenv(
                "NETEASE_EMAIL_AUTH_CODE",
                ""
            ),

        "imap_host":
            "imap.163.com",

        "imap_port":
            993
    }
}


# =========================================================
# Header 解码
# =========================================================

def decode_mime_header(
    value
):

    if not value:
        return ""

    decoded_parts = decode_header(
        value
    )

    result = []

    for part, charset in decoded_parts:

        if isinstance(
            part,
            bytes
        ):

            charset = (
                charset
                or
                "utf-8"
            )

            try:

                result.append(
                    part.decode(
                        charset,
                        errors="replace"
                    )
                )

            except (
                LookupError,
                UnicodeDecodeError
            ):

                result.append(
                    part.decode(
                        "utf-8",
                        errors="replace"
                    )
                )

        else:

            result.append(
                str(part)
            )

    return "".join(
        result
    )


# =========================================================
# 日期处理
# =========================================================

def parse_email_date(
    value
):

    if not value:
        return ""

    try:

        dt = parsedate_to_datetime(
            value
        )

        return dt.strftime(
            "%Y-%m-%d %H:%M:%S"
        )

    except Exception:

        return value


# =========================================================
# 连接邮箱
# =========================================================

def connect_imap(
    account_name
):

    account = EMAIL_ACCOUNTS.get(
        account_name
    )

    if not account:

        raise ValueError(
            f"未知邮箱账户：{account_name}"
        )

    email_address = account.get(
        "email"
    )

    auth_code = account.get(
        "auth_code"
    )

    if not email_address:

        raise ValueError(
            f"{account_name} 邮箱地址未配置"
        )

    if not auth_code:

        raise ValueError(
            f"{account_name} 邮箱授权码未配置"
        )

    client = imaplib.IMAP4_SSL(
        account["imap_host"],
        account["imap_port"]
    )

    client.login(
        email_address,
        auth_code
    )


    # =========================================================
    # 网易 163 IMAP 特殊要求
    # 登录成功后必须发送 ID 命令，
    # 否则 SELECT / EXAMINE INBOX 会返回 Unsafe Login
    # =========================================================

    if account_name == "163":

        # Python 当前 imaplib 尚未直接暴露 ID 命令，
        # 手动注册为 AUTH 状态可调用
        imaplib.Commands["ID"] = (
            "AUTH",
        )

        client_id = (
            '("name" "AI-Job-Coach" '
            '"version" "1.0" '
            '"vendor" "Local")'
        )

        id_status, id_data = (
            client._simple_command(
                "ID",
                client_id
            )
        )

        if id_status != "OK":

            raise RuntimeError(
                "163 IMAP ID 身份声明失败："
                f"{id_data}"
            )


    return client


# =========================================================
# 获取邮件头
# =========================================================

def fetch_recent_email_headers(
    account_name,
    limit=5,
    unread_only=False
):

    client = None

    try:

        client = connect_imap(
            account_name
        )

        status, _ = client.select(
            "INBOX",
            readonly=True
        )

        if status != "OK":

            raise RuntimeError(
                "无法打开收件箱"
            )


        search_rule = (
            "UNSEEN"
            if unread_only
            else "ALL"
        )


        status, data = client.uid(
            "search",
            None,
            search_rule
        )


        if (
            status != "OK"
            or
            not data
        ):

            return []


        uid_list = (
            data[0]
            .split()
        )


        # 只取最近 N 封
        recent_uids = (
            uid_list[-limit:]
        )


        results = []


        for uid in reversed(
            recent_uids
        ):

            status, message_data = (
                client.uid(
                    "fetch",
                    uid,
                    (
                        "(BODY.PEEK[HEADER.FIELDS "
                        "(FROM SUBJECT DATE MESSAGE-ID)])"
                    )
                )
            )


            if status != "OK":

                continue


            raw_header = None


            for response_part in message_data:

                if isinstance(
                    response_part,
                    tuple
                ):

                    raw_header = (
                        response_part[1]
                    )

                    break


            if not raw_header:

                continue


            message = (
                email.message_from_bytes(
                    raw_header
                )
            )


            result = {

                "account":
                    account_name,

                "uid":
                    uid.decode(
                        "utf-8"
                    ),

                "message_id":
                    (
                        message.get(
                            "Message-ID",
                            ""
                        )
                        .strip()
                    ),

                "sender":
                    decode_mime_header(
                        message.get(
                            "From",
                            ""
                        )
                    ),

                "subject":
                    decode_mime_header(
                        message.get(
                            "Subject",
                            ""
                        )
                    ),

                "received_at":
                    parse_email_date(
                        message.get(
                            "Date",
                            ""
                        )
                    )

            }


            results.append(
                result
            )


        return results


    finally:

        if client:

            try:

                client.logout()

            except Exception:

                pass


# =========================================================
# 测试连接
# =========================================================

def test_email_connection(
    account_name
):

    client = None

    try:

        client = connect_imap(
            account_name
        )

        status, _ = client.select(
            "INBOX",
            readonly=True
        )

        return (
            status == "OK"
        )

    finally:

        if client:

            try:

                client.logout()

            except Exception:

                pass

# =========================================================
# 邮件正文提取
# =========================================================

def extract_email_body(
    message
):

    plain_text = ""
    html_text = ""

    if message.is_multipart():

        for part in message.walk():

            content_type = part.get_content_type()

            disposition = str(
                part.get(
                    "Content-Disposition",
                    ""
                )
            ).lower()

            # 跳过附件
            if "attachment" in disposition:
                continue

            payload = part.get_payload(
                decode=True
            )

            if not payload:
                continue

            charset = (
                part.get_content_charset()
                or "utf-8"
            )

            try:

                text = payload.decode(
                    charset,
                    errors="replace"
                )

            except Exception:

                text = payload.decode(
                    "utf-8",
                    errors="replace"
                )


            if content_type == "text/plain":

                plain_text += (
                    text
                    + "\n"
                )

            elif content_type == "text/html":

                html_text += (
                    text
                    + "\n"
                )

    else:

        payload = message.get_payload(
            decode=True
        )

        if payload:

            charset = (
                message.get_content_charset()
                or "utf-8"
            )

            try:

                text = payload.decode(
                    charset,
                    errors="replace"
                )

            except Exception:

                text = payload.decode(
                    "utf-8",
                    errors="replace"
                )


            if (
                message.get_content_type()
                == "text/html"
            ):

                html_text = text

            else:

                plain_text = text


    # 优先使用纯文本正文
    if plain_text.strip():

        return plain_text.strip()


    # 如果只有 HTML，进行简单清洗
    if html_text.strip():

        import re
        from html import unescape

        text = re.sub(
            r"<style.*?>.*?</style>",
            "",
            html_text,
            flags=re.S | re.I
        )

        text = re.sub(
            r"<script.*?>.*?</script>",
            "",
            text,
            flags=re.S | re.I
        )

        text = re.sub(
            r"<br\s*/?>",
            "\n",
            text,
            flags=re.I
        )

        text = re.sub(
            r"</p>",
            "\n",
            text,
            flags=re.I
        )

        text = re.sub(
            r"<[^>]+>",
            "",
            text
        )

        text = unescape(
            text
        )

        text = re.sub(
            r"\n\s*\n+",
            "\n\n",
            text
        )

        return text.strip()


    return ""


# =========================================================
# 按 UID 读取完整邮件
# =========================================================

def fetch_email_by_uid(
    account_name,
    uid
):

    client = None

    try:

        client = connect_imap(
            account_name
        )

        status, _ = client.select(
            "INBOX",
            readonly=True
        )

        if status != "OK":

            raise RuntimeError(
                "无法打开收件箱"
            )


        status, message_data = (
            client.uid(
                "fetch",
                str(uid),
                "(BODY.PEEK[])"
            )
        )


        if status != "OK":

            raise RuntimeError(
                f"读取邮件失败：{uid}"
            )


        raw_email = None


        for response_part in message_data:

            if isinstance(
                response_part,
                tuple
            ):

                raw_email = (
                    response_part[1]
                )

                break


        if not raw_email:

            return None


        message = (
            email.message_from_bytes(
                raw_email
            )
        )


        return {

            "account":
                account_name,

            "uid":
                str(uid),

            "message_id":
                (
                    message.get(
                        "Message-ID",
                        ""
                    )
                    .strip()
                ),

            "sender":
                decode_mime_header(
                    message.get(
                        "From",
                        ""
                    )
                ),

            "subject":
                decode_mime_header(
                    message.get(
                        "Subject",
                        ""
                    )
                ),

            "received_at":
                parse_email_date(
                    message.get(
                        "Date",
                        ""
                    )
                ),

            "body":
                extract_email_body(
                    message
                )

        }


    finally:

        if client:

            try:

                client.logout()

            except Exception:

                pass