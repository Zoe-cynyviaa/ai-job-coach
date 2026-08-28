import os
import json

from core.llm import llm


BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

PROMPT_PATH = os.path.join(
    BASE_DIR,
    "prompts",
    "application_message_prompt.md"
)


def load_prompt():
    with open(
        PROMPT_PATH,
        "r",
        encoding="utf-8"
    ) as f:
        return f.read()


def extract_json(text):
    text = str(text).strip()

    if text.startswith("```"):
        text = text.replace(
            "```json",
            "",
            1
        ).replace(
            "```",
            "",
            1
        ).strip()

    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1:
        return None

    try:
        return json.loads(
            text[start:end + 1]
        )
    except json.JSONDecodeError:
        return None


def generate_application_message(
    job_profile,
    resume
):
    prompt = load_prompt()

    final_prompt = (
        prompt
        .replace(
            "{job_profile}",
            json.dumps(
                job_profile,
                ensure_ascii=False,
                indent=2
            )
        )
        .replace(
            "{resume}",
            str(resume)
        )
    )

    response = llm.invoke(
        final_prompt
    )

    result = extract_json(
        response.content
    )

    if not result:
        return {
            "boss_message": "",
            "email_subject": "",
            "email_body": "",
            "raw": response.content
        }

    return {
        "boss_message":
            result.get(
                "boss_message",
                ""
            ),

        "email_subject":
            result.get(
                "email_subject",
                ""
            ),

        "email_body":
            result.get(
                "email_body",
                ""
            )
    }