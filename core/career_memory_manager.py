import os
import shutil


BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

RESUME_DIR = os.path.join(
    BASE_DIR,
    "resume"
)

CAREER_MEMORY_PATH = os.path.join(
    RESUME_DIR,
    "career_memory.md"
)

CAREER_MEMORY_EXAMPLE_PATH = os.path.join(
    RESUME_DIR,
    "career_memory.example.md"
)


DEFAULT_CONTENT = """# Career Memory

> This local file stores career facts explicitly provided and confirmed by the user.

## Rules

- Only store verified user-provided facts.
- Do not infer nonexistent experience.
- Do not invent metrics, tools or outcomes.

---

# Confirmed Career Facts

"""


def ensure_career_memory():

    os.makedirs(
        RESUME_DIR,
        exist_ok=True
    )

    if os.path.exists(
        CAREER_MEMORY_PATH
    ):
        return

    if os.path.exists(
        CAREER_MEMORY_EXAMPLE_PATH
    ):

        shutil.copyfile(
            CAREER_MEMORY_EXAMPLE_PATH,
            CAREER_MEMORY_PATH
        )

    else:

        with open(
            CAREER_MEMORY_PATH,
            "w",
            encoding="utf-8"
        ) as f:

            f.write(
                DEFAULT_CONTENT
            )


def load_career_memory():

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