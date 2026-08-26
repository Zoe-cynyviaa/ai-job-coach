import os
import json
import shutil

from core.llm import llm
from core.career_memory_manager import (
    load_career_memory
)


BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)


PROMPT_PATH = os.path.join(
    BASE_DIR,
    "prompts",
    "resume_adapter_prompt.md"
)

RESUME_PATH = os.path.join(
    BASE_DIR,
    "resume",
    "base_resume.md"
)

RESUME_EXAMPLE_PATH = os.path.join(
    BASE_DIR,
    "resume",
    "base_resume.example.md"
)

RULES_PATH = os.path.join(
    BASE_DIR,
    "resume",
    "resume_rules.md"
)


def load_file(path):

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as f:

        return f.read()


def ensure_base_resume():

    if os.path.exists(
        RESUME_PATH
    ):
        return

    if not os.path.exists(
        RESUME_EXAMPLE_PATH
    ):

        raise FileNotFoundError(
            "Missing resume/base_resume.example.md"
        )

    shutil.copyfile(
        RESUME_EXAMPLE_PATH,
        RESUME_PATH
    )


def adapt_resume(
    job_profile
):

    """
    Generate a job-targeted resume using verified
    candidate facts and the current job profile.
    """

    ensure_base_resume()

    resume_memory = load_file(
        RESUME_PATH
    )

    career_memory = load_career_memory()

    resume_rules = load_file(
        RULES_PATH
    )

    prompt = load_file(
        PROMPT_PATH
    )

    final_prompt = prompt.format(

        job_profile=json.dumps(
            job_profile,
            ensure_ascii=False,
            indent=2
        ),

        resume_memory=resume_memory,

        career_memory=career_memory,

        resume_rules=resume_rules

    )

    response = llm.invoke(
        final_prompt
    )

    return response.content