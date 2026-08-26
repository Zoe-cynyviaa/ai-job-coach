import json

from core.vision_llm import (
    analyze_image
)


def parse_jd_image(
    image_path
):

    """
    Convert a JD screenshot into structured data.
    """

    prompt = """
Please analyze the uploaded job-description screenshot.

Return ONLY valid JSON using this structure:

{
  "company": "",
  "position": "",
  "location": "",
  "salary": "",
  "responsibilities": [],
  "requirements": [],
  "skills": []
}

Rules:

1. If information cannot be confirmed from the screenshot, use an empty string or empty list.
2. Do not invent information that is not present in the screenshot.
3. Output JSON only.
"""

    result = analyze_image(
        image_path,
        prompt
    )

    try:

        jd_json = json.loads(
            result
        )

    except Exception:

        jd_json = {
            "raw_text":
                result
        }

    return jd_json