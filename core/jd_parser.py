# core/jd_parser.py

import json

from core.vision_llm import analyze_image



def parse_jd_image(image_path):

    """
    Convert JD screenshot into structured data.
    """


    prompt = """

IMPORTANT EXTRACTION RULES:

1. Company name must be extracted directly from visible text in the JD image.
   - Do NOT infer, guess, rewrite, translate, or invent a company name.
   - Brand names such as "Insta360" should be preserved if they appear in the image.
   - If both a Chinese company/brand name and English brand name appear, preserve both when possible.
   - Example: "影石创新 Insta360"

2. Position title must be copied from the JD as faithfully as possible.
   Do not rename the position based on your interpretation.

3. Product or business names must ONLY be returned when explicitly mentioned in the JD.
   Do not invent names such as "核心影像编辑App".

4. Distinguish extraction from inference:
   - company / position / location = extraction only
   - responsibilities / requirements = extraction or faithful summarization
   - Do NOT put inferred business information into factual fields.

5. If a factual field cannot be read confidently, return an empty string "".
   It is better to return "" than to guess.

6. Before returning JSON, verify:
   - Is every company/brand/product name actually visible in the image?
   - If not, remove it.    

NEVER generate a plausible company name from the industry or job description.
Company names are extraction fields, not reasoning fields.
   
请分析这个岗位截图。

请严格按照JSON格式输出：

{
    "company":"",
    "position":"",
    "location":"",
    "salary":"",
    "responsibilities":[],
    "requirements":[],
    "skills":[]
}


要求：

1. 不确定的信息填写空字符串
2. 不要添加截图中不存在的信息
3. 只输出JSON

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

            "raw_text": result

        }


    return jd_json



if __name__ == "__main__":


    jd = parse_jd_image(
        "test.png"
    )


    print(
        json.dumps(
            jd,
            ensure_ascii=False,
            indent=2
        )
    )