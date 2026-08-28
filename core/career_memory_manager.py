import os


BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)


CAREER_MEMORY_PATH = os.path.join(
    BASE_DIR,
    "resume",
    "career_memory.md"
)


DEFAULT_CONTENT = """# Career Memory

> 本文件用于记录通过 Job Coach 对话补充、确认的个人经历事实。
> 仅保存用户真实提供并确认的信息。
> 不得根据模型推测补充不存在的经历、数据或成果。

---

# 补充经历记录
"""


def ensure_career_memory():

    """
    确保 Career Memory 文件存在
    """

    if not os.path.exists(
        CAREER_MEMORY_PATH
    ):

        with open(
            CAREER_MEMORY_PATH,
            "w",
            encoding="utf-8"
        ) as f:

            f.write(
                DEFAULT_CONTENT
            )


def load_career_memory():

    """
    读取 Career Memory
    """

    ensure_career_memory()

    with open(
        CAREER_MEMORY_PATH,
        "r",
        encoding="utf-8"
    ) as f:

        return f.read()


def append_career_memory(
    content
):

    """
    将新的真实经历补充到 Career Memory

    只追加，不覆盖已有内容
    """

    ensure_career_memory()

    content = str(
        content
    ).strip()

    if not content:

        return False

    with open(
        CAREER_MEMORY_PATH,
        "a",
        encoding="utf-8"
    ) as f:

        f.write(
            "\n\n---\n\n"
        )

        f.write(
            content
        )

        f.write(
            "\n"
        )

    return True